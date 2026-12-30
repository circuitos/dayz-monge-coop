    // Solo IA de las patrullas marcadas por el panel. Las referencias a entidades son débiles.
    // eAIGroup no hereda de Managed. Se guardan identificadores para evitar punteros colgantes.
    ref array<eAIBase> m_MongeRevisados = new array<eAIBase>;
    ref array<eAIBase> m_MongeCaidos = new array<eAIBase>;
    ref array<int> m_MongeBajas = new array<int>;
    ref array<int> m_MongeViajeros = new array<int>;
    ref array<int> m_MongeSalidas = new array<int>;
    ref array<vector> m_MongeDestinos = new array<vector>;
    ref array<vector> m_MongeImanes = new array<vector>;
    int m_MongePulso;

    override void OnInit()
    {
        super.OnInit();
@IMANES@
        GetGame().GetCallQueue(CALL_CATEGORY_GAMEPLAY).CallLater(MongePatrullas, 1000, true);
    }

    override void OnMissionFinish()
    {
        GetGame().GetCallQueue(CALL_CATEGORY_GAMEPLAY).Remove(MongePatrullas);
        super.OnMissionFinish();
    }

    void MongePatrullas()
    {
        bool botin = @BOTIN@;
        if (botin)
            MongeSuministros();
        m_MongePulso++;
        if (m_MongePulso % 5 == 0)
            MongeRelevo();
        if (m_MongePulso % 30 == 0)
        {
            MongeLimpiar();
            MongeAtraer();
        }
    }

    bool MongePropio(eAIGroup grupo)
    {
        if (!grupo)
            return false;
        return grupo.GetName().IndexOf("Monge113_") == 0;
    }

    float MongeMetros(vector a, vector b)
    {
        float dx = a[0] - b[0];
        float dz = a[2] - b[2];
        return Math.Sqrt(dx * dx + dz * dz);
    }

    void MongeSuministros()
    {
        for (int i = m_MongeRevisados.Count() - 1; i >= 0; i--)
        {
            if (!m_MongeRevisados[i] || !m_MongeRevisados[i].IsAlive())
                m_MongeRevisados.Remove(i);
        }
        int lote = 0;
        foreach (eAIBase bot: eAIBase.eAI_GetAll())
        {
            if (!bot || !bot.IsAlive() || bot.GetIdentity() || m_MongeRevisados.Find(bot) >= 0)
                continue;
            if (!MongePropio(bot.GetGroup()))
                continue;
            m_MongeRevisados.Insert(bot);
            MongeAbastecer(bot);
            lote++;
            if (lote >= 4)
                break;
        }
    }

    // Expansion bloquea el origen de una patrulla eliminada mientras conserve cadáveres en el grupo
    // y haya jugadores dentro del radio de retirada. Se sueltan los cadáveres sin borrarlos.
    void MongeRelevo()
    {
        foreach (eAIBase bot: eAIBase.eAI_GetAll())
        {
            if (!bot || bot.IsAlive() || m_MongeCaidos.Find(bot) >= 0 || !MongePropio(bot.GetGroup()))
                continue;
            m_MongeCaidos.Insert(bot);
            m_MongeBajas.Insert(GetGame().GetTime());
        }
        int primero = 0;
        foreach (eAIGroup grupo: eAIGroup.GetAll())
        {
            if (!MongePropio(grupo) || grupo.Count() > 0)
                continue;
            int bajas = grupo.DeceasedCount();
            if (bajas == 0)
                continue;
            for (int i = 0; i < bajas; i++)
                grupo.RemoveDeceased(primero);
            Print("[MongeRelevo] Origen liberado con bajas " + bajas.ToString());
        }
    }

    // Los cadáveres sueltos se retiran a los 20 min, o antes si hay más de 40, siempre sin jugadores a 100 m.
    void MongeLimpiar()
    {
        array<Man> humanos = new array<Man>;
        GetGame().GetPlayers(humanos);
        int ahora = GetGame().GetTime();
        int sobran = m_MongeCaidos.Count() - 40;
        for (int i = m_MongeCaidos.Count() - 1; i >= 0; i--)
        {
            eAIBase cuerpo = m_MongeCaidos[i];
            if (cuerpo)
            {
                if (ahora - m_MongeBajas[i] < 1200000 && i >= sobran)
                    continue;
                bool cerca = false;
                foreach (Man humano: humanos)
                {
                    if (humano && humano.GetIdentity() && MongeMetros(humano.GetPosition(), cuerpo.GetPosition()) < 100)
                        cerca = true;
                }
                if (cerca)
                    continue;
                GetGame().ObjectDelete(cuerpo);
            }
            m_MongeCaidos.RemoveOrdered(i);
            m_MongeBajas.RemoveOrdered(i);
        }
    }

    // Cada 30 s una patrulla ociosa puede encaminarse a la zona imán más próxima. Máximo de tres en ruta.
    void MongeAtraer()
    {
        if (m_MongeImanes.Count() == 0)
            return;
        int ahora = GetGame().GetTime();
        array<int> vigentes = new array<int>;
        array<eAIGroup> candidatos = new array<eAIGroup>;
        array<vector> metas = new array<vector>;
        foreach (eAIGroup grupo: eAIGroup.GetAll())
        {
            if (!MongePropio(grupo) || grupo.Count() == 0)
                continue;
            DayZPlayerImplement jefe = grupo.GetFormationLeader();
            if (!jefe)
                continue;
            vector aqui = jefe.GetPosition();
            int viaje = m_MongeViajeros.Find(grupo.GetID());
            if (viaje >= 0)
            {
                if (MongeMetros(aqui, m_MongeDestinos[viaje]) > 80 && ahora - m_MongeSalidas[viaje] < 1200000)
                {
                    vigentes.Insert(grupo.GetID());
                    continue;
                }
                grupo.ClearWaypoints();
                grupo.SetWaypointBehaviour(eAIWaypointBehavior.ROAMING_LOCAL);
                continue;
            }
            if (grupo.IsInCombat() || grupo.GetWaypointBehaviour() != eAIWaypointBehavior.ROAMING || grupo.GetFaction().IsInherited(eAIFactionCivilian))
                continue;
            float menor = 2500;
            vector meta = vector.Zero;
            foreach (vector zona: m_MongeImanes)
            {
                float lejos = MongeMetros(aqui, zona);
                if (lejos < menor)
                {
                    menor = lejos;
                    meta = zona;
                }
            }
            if (menor < 450 || menor >= 2500)
                continue;
            candidatos.Insert(grupo);
            metas.Insert(meta);
        }
        for (int i = m_MongeViajeros.Count() - 1; i >= 0; i--)
        {
            if (vigentes.Find(m_MongeViajeros[i]) >= 0)
                continue;
            m_MongeViajeros.RemoveOrdered(i);
            m_MongeSalidas.RemoveOrdered(i);
            m_MongeDestinos.RemoveOrdered(i);
        }
        if (candidatos.Count() == 0 || m_MongeViajeros.Count() >= 3)
            return;
        int suerte = candidatos.GetRandomIndex();
        eAIGroup elegido = candidatos[suerte];
        vector centro = metas[suerte];
        float angulo = Math.RandomFloat(0, 6.283185);
        float paso = Math.RandomFloat(40, 200);
        float x = centro[0] + paso * Math.Cos(angulo);
        float z = centro[2] + paso * Math.Sin(angulo);
        if (GetGame().SurfaceIsSea(x, z) || GetGame().SurfaceIsPond(x, z))
            return;
        vector destino = Vector(x, GetGame().SurfaceY(x, z), z);
        elegido.ClearWaypoints();
        elegido.AddWaypoint(destino);
        elegido.SetWaypointBehaviour(eAIWaypointBehavior.ONCE);
        m_MongeViajeros.Insert(elegido.GetID());
        m_MongeSalidas.Insert(ahora);
        m_MongeDestinos.Insert(destino);
        Print("[MongeIman] Patrulla en ruta hacia X " + Math.Round(x).ToString() + " Z " + Math.Round(z).ToString());
    }

    void MongeBolsas(EntityAI padre, array<EntityAI> bolsas)
    {
        for (int i = 0; i < padre.GetInventory().AttachmentCount(); i++)
        {
            EntityAI prenda = padre.GetInventory().GetAttachmentFromIndex(i);
            if (!prenda || prenda.IsRuined())
                continue;
            if (prenda.GetInventory().GetCargo())
                bolsas.Insert(prenda);
            MongeBolsas(prenda, bolsas);
        }
    }

    int MongeOcupado(array<EntityAI> bolsas, out int capacidad)
    {
        capacidad = 0;
        int usadas = 0;
        foreach (EntityAI bolsa: bolsas)
        {
            CargoBase carga = bolsa.GetInventory().GetCargo();
            capacidad += carga.GetWidth() * carga.GetHeight();
            for (int j = 0; j < carga.GetItemCount(); j++)
            {
                int ancho, alto;
                if (carga.GetItemSize(j, ancho, alto))
                    usadas += ancho * alto;
            }
        }
        return usadas;
    }

    ItemBase MongeGuardar(array<EntityAI> bolsas, string tipo)
    {
        foreach (EntityAI bolsa: bolsas)
        {
            ItemBase cosa = ItemBase.Cast(bolsa.GetInventory().CreateEntityInCargo(tipo));
            if (cosa)
            {
                cosa.SetHealth01("", "", Math.RandomFloat(0.55, 1.0));
                return cosa;
            }
        }
        return null;
    }

    void MongeReserva(Weapon_Base arma, array<EntityAI> bolsas)
    {
        string tipo;
        Magazine actual = arma.GetMagazine(0);
        if (actual)
            tipo = actual.GetType();
        else if (arma.GetMagazineTypeCount(0) > 0)
            tipo = arma.GetRandomMagazineTypeName(0);
        else
        {
            TStringArray sueltas = new TStringArray;
            GetGame().ConfigGetTextArray("CfgWeapons " + arma.GetType() + " chamberableFrom", sueltas);
            if (sueltas.Count())
                tipo = sueltas[sueltas.GetRandomIndex()];
        }
        if (tipo == "")
        {
            Print("[MongeBotin] Sin reserva compatible para " + arma.GetType());
            return;
        }
        Magazine repuesto = Magazine.Cast(MongeGuardar(bolsas, tipo));
        if (repuesto)
            repuesto.ServerSetAmmoCount(Math.RandomIntInclusive(Math.Ceil(repuesto.GetAmmoMax() * 0.5), repuesto.GetAmmoMax()));
        else
            Print("[MongeBotin] Sin hueco para " + tipo);
    }

    void MongeAbastecer(eAIBase bot)
    {
        array<EntityAI> bolsas = new array<EntityAI>;
        MongeBolsas(bot, bolsas);
        int capacidad;
        int usadas = MongeOcupado(bolsas, capacidad);
        if (capacidad - usadas < 8 && !bot.FindAttachmentBySlotName("Back"))
        {
            EntityAI mochila = bot.GetInventory().CreateAttachment("TaloonBag_Green");
            if (mochila && mochila.GetInventory().GetCargo())
            {
                bolsas.Insert(mochila);
                usadas = MongeOcupado(bolsas, capacidad);
            }
        }
        if (capacidad <= 0)
        {
            Print("[MongeBotin] Sin capacidad");
            return;
        }

        array<EntityAI> objetos = new array<EntityAI>;
        bot.GetInventory().EnumerateInventory(InventoryTraversalType.PREORDER, objetos);
        EntityAI manos = bot.GetHumanInventory().GetEntityInHands();
        if (manos && objetos.Find(manos) == -1)
            objetos.Insert(manos);
        foreach (EntityAI elemento: objetos)
        {
            Weapon_Base arma = Weapon_Base.Cast(elemento);
            if (arma && !arma.IsRuined())
                MongeReserva(arma, bolsas);
        }

        // La munición propia queda fuera del recorte. Agua o comida, una de las dos.
        bool conAgua = Math.RandomIntInclusive(0, 1) == 1;
        ItemBase bebida;
        if (conAgua)
        {
            bebida = MongeGuardar(bolsas, "Canteen");
            if (!bebida)
                bebida = MongeGuardar(bolsas, "WaterBottle");
        }
        if (bebida)
        {
            bebida.SetLiquidType(LIQUID_WATER);
            bebida.SetQuantityMax();
            bebida.RemoveAllAgents();
        }
        else if (conAgua)
            Print("[MongeBotin] Sin hueco para agua");

        TStringArray comida = {"TunaCan","SardinesCan","Zagorky","PeachesCan","Honey","SpaghettiCan","BakedBeansCan"};
        if (!conAgua && !MongeGuardar(bolsas, comida[comida.GetRandomIndex()]))
        {
            if (!MongeGuardar(bolsas, "Zagorky"))
                Print("[MongeBotin] Sin hueco para comida");
        }

        TStringArray utiles = {"SewingKit","DuctTape","ChernarusMap","Rope","HuntingKnife","Compass","Flashlight","BandageDressing","LeatherSewingKit","Hatchet","Wrench","CanOpener","SodaCan_Kvass","WeaponCleaningKit","DisinfectantSpray","Binoculars","Heatpack","KitchenKnife","Matchbox","Battery9V","PurificationTablets","Rag","PetrolLighter","TunaCan","SardinesCan","BakedBeansCan","PeachesCan","Zagorky","SpaghettiCan"};
        TStringArray pequenos = {"Battery9V","Rag","Matchbox","Zagorky","BandageDressing","Heatpack"};
        int objetivo = Math.RandomIntInclusive(25, 32);
        for (int i = 0; i < 64; i++)
        {
            usadas = MongeOcupado(bolsas, capacidad);
            if (usadas * 100 >= capacidad * objetivo)
                break;
            string tipo;
            if (utiles.Count())
            {
                int indice = utiles.GetRandomIndex();
                tipo = utiles[indice];
                utiles.Remove(indice);
            }
            else
                tipo = pequenos[pequenos.GetRandomIndex()];
            MongeGuardar(bolsas, tipo);
        }
        usadas = MongeOcupado(bolsas, capacidad);
        Print("[MongeBotin] Casillas " + usadas.ToString() + "/" + capacidad.ToString());
    }
