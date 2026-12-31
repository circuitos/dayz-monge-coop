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
            MongeObservar();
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
        array<eAIBase> agentes = eAIBase.eAI_GetAll();
        if (!agentes)
            return;
        for (int indiceBot = agentes.Count() - 1; indiceBot >= 0; indiceBot--)
        {
            if (indiceBot >= agentes.Count())
                continue;
            eAIBase bot = agentes[indiceBot];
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
        array<eAIBase> agentes = eAIBase.eAI_GetAll();
        if (!agentes)
            return;
        for (int indiceBot = agentes.Count() - 1; indiceBot >= 0; indiceBot--)
        {
            if (indiceBot >= agentes.Count())
                continue;
            eAIBase bot = agentes[indiceBot];
            if (!bot || bot.IsAlive() || m_MongeCaidos.Find(bot) >= 0 || !MongePropio(bot.GetGroup()))
                continue;
            m_MongeCaidos.Insert(bot);
            m_MongeBajas.Insert(GetGame().GetTime());
        }
        int primero = 0;
        array<ref eAIGroup> grupos = eAIGroup.GetAll();
        if (!grupos)
            return;
        for (int indiceGrupo = grupos.Count() - 1; indiceGrupo >= 0; indiceGrupo--)
        {
            if (indiceGrupo >= grupos.Count())
                continue;
            eAIGroup grupo = grupos[indiceGrupo];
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
                if (cerca || cuerpo.IsAlive())
                    continue;
                GetGame().ObjectDelete(cuerpo);
            }
            m_MongeCaidos.RemoveOrdered(i);
            m_MongeBajas.RemoveOrdered(i);
        }
    }

    // Muestras de estado, no recuentos de maniobras ni de jugadores.
    void MongeObservar()
    {
        array<eAIBase> agentes = eAIBase.eAI_GetAll();
        if (!agentes)
            return;
        int vivos = 0;
        int cubiertos = 0;
        int techo = 0;
        for (int i = 0; i < agentes.Count(); i++)
        {
            eAIBase bot = agentes[i];
            if (!bot || !bot.IsAlive() || !MongePropio(bot.GetGroup()))
                continue;
            vivos++;
            if (bot.m_eAI_IsInCover)
                cubiertos++;
            if (MiscGameplayFunctions.IsUnderRoof(bot))
                techo++;
        }
        if (vivos > 0)
            Print("[MongeTactica] Vivas " + vivos.ToString() + " cubiertas " + cubiertos.ToString() + " techo " + techo.ToString());
    }

    // Mismos filtros de exclusión que la exploración local de Expansion.
    vector MongeEdificio(vector referencia, vector origen)
    {
        auto ajustes = GetExpansionSettings().GetAILocation();
        if (!ajustes || !ajustes.ExcludedRoamingBuildings)
            return referencia;
        array<Object> cerca = new array<Object>;
        GetGame().GetObjectsAtPosition(referencia, 85, cerca, null);
        float mejor = 85;
        vector destino = referencia;
        foreach (Object objeto: cerca)
        {
            BuildingBase casa = BuildingBase.Cast(objeto);
            if (!casa || !casa.Expansion_IsEnterable())
                continue;
            string tipo = casa.GetType();
            tipo.ToLower();
            if (ExpansionString.StartsWithAny(tipo, ajustes.ExcludedRoamingBuildings))
                continue;
            vector punto = casa.eAI_GetRoamingPosition(origen);
            float distancia = MongeMetros(punto, referencia);
            if (distancia >= mejor || GetGame().SurfaceIsPond(punto[0], punto[2]) || GetGame().SurfaceIsSea(punto[0], punto[2]))
                continue;
            if (EffectArea.s_Expansion_DangerousAreas && EffectArea.s_Expansion_DangerousAreas.IsPointInside(punto))
                continue;
            mejor = distancia;
            destino = punto;
        }
        return destino;
    }

    // Revisar cada 30 s. Enviar como máximo un grupo cada dos minutos.
    void MongeAtraer()
    {
        if (m_MongeImanes.Count() == 0)
            return;
        int ahora = GetGame().GetTime();
        array<int> vigentes = new array<int>;
        array<int> candidatos = new array<int>;
        array<vector> metas = new array<vector>;
        array<ref eAIGroup> grupos = eAIGroup.GetAll();
        if (!grupos)
            return;
        for (int indiceGrupo = grupos.Count() - 1; indiceGrupo >= 0; indiceGrupo--)
        {
            if (indiceGrupo >= grupos.Count())
                continue;
            eAIGroup grupo = grupos[indiceGrupo];
            if (!MongePropio(grupo) || grupo.Count() == 0)
                continue;
            DayZPlayerImplement jefe = grupo.GetFormationLeader();
            if (!jefe)
                continue;
            vector aqui = jefe.GetPosition();
            int viaje = m_MongeViajeros.Find(grupo.GetID());
            if (viaje >= 0)
            {
                if (grupo.IsInCombat() || (MongeMetros(aqui, m_MongeDestinos[viaje]) > 6 && ahora - m_MongeSalidas[viaje] < 600000))
                {
                    vigentes.Insert(grupo.GetID());
                    continue;
                }
                grupo.ClearWaypoints();
                grupo.SetWaypointBehaviour(eAIWaypointBehavior.ROAMING_LOCAL);
                continue;
            }
            if (!grupo.GetFaction() || grupo.IsInCombat() || grupo.GetWaypointBehaviour() != eAIWaypointBehavior.ROAMING || grupo.GetFaction().IsInherited(eAIFactionCivilian))
                continue;
            // Dejar que las patrullas locales terminen de explorar interiores.
            if (grupo.Count() < 2 || MiscGameplayFunctions.IsUnderRoof(jefe))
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
            candidatos.Insert(grupo.GetID());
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
        if (candidatos.Count() == 0 || m_MongeViajeros.Count() >= 1 || m_MongePulso % 120 != 0)
            return;
        int suerte = candidatos.GetRandomIndex();
        eAIGroup elegido = eAIGroup.GetGroupByID(candidatos[suerte]);
        if (!MongePropio(elegido) || elegido.IsInCombat() || !elegido.GetFormationLeader())
            return;
        vector centro = metas[suerte];
        float angulo = Math.RandomFloat(0, 6.283185);
        float paso = Math.RandomFloat(180, 400);
        float x = centro[0] + paso * Math.Cos(angulo);
        float z = centro[2] + paso * Math.Sin(angulo);
        if (GetGame().SurfaceIsSea(x, z) || GetGame().SurfaceIsPond(x, z))
            return;
        vector destino = Vector(x, GetGame().SurfaceY(x, z), z);
        vector interior = MongeEdificio(destino, elegido.GetFormationLeader().GetPosition());
        if (interior != destino)
        {
            destino = interior;
            Print("[MongeIman] Objetivo de edificio");
        }
        if (EffectArea.s_Expansion_DangerousAreas && EffectArea.s_Expansion_DangerousAreas.IsPointInside(destino))
            return;
        elegido.ClearWaypoints();
        elegido.AddWaypoint(destino);
        elegido.SetWaypointBehaviour(eAIWaypointBehavior.ONCE);
        m_MongeViajeros.Insert(elegido.GetID());
        m_MongeSalidas.Insert(ahora);
        m_MongeDestinos.Insert(destino);
        Print("[MongeIman] Patrulla en ruta hacia X " + Math.Round(destino[0]).ToString() + " Z " + Math.Round(destino[2]).ToString());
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

    Magazine MongeMunicion(array<EntityAI> bolsas, string tipo)
    {
        if (tipo == "")
            return null;
        Magazine repuesto = Magazine.Cast(MongeGuardar(bolsas, tipo));
        if (repuesto)
        {
            int maximo = repuesto.GetAmmoMax();
            repuesto.ServerSetAmmoCount(Math.RandomIntInclusive(Math.Ceil(maximo * 0.5), maximo));
        }
        return repuesto;
    }

    Magazine MongeReserva(Weapon_Base arma, array<EntityAI> bolsas)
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
        return MongeMunicion(bolsas, tipo);
    }

    Magazine MongeReservaPropia(eAIBase bot, array<EntityAI> bolsas)
    {
        array<EntityAI> objetos = new array<EntityAI>;
        bot.GetInventory().EnumerateInventory(InventoryTraversalType.PREORDER, objetos);
        EntityAI manos = bot.GetHumanInventory().GetEntityInHands();
        if (manos && objetos.Find(manos) == -1)
            objetos.InsertAt(manos, 0);
        foreach (EntityAI elemento: objetos)
        {
            Weapon_Base arma = Weapon_Base.Cast(elemento);
            if (!arma || arma.IsRuined())
                continue;
            Magazine reserva = MongeReserva(arma, bolsas);
            if (reserva)
                return reserva;
        }
        return null;
    }

    // Historial común de suplementos colocados. La munición se sortea aparte.
    ref array<string> m_MongeRecientes = new array<string>;

    bool MongeHallazgo(eAIBase bot, array<EntityAI> bolsas, string tipo)
    {
        ItemBase objeto = MongeGuardar(bolsas, tipo);
        if (!objeto && tipo == "BaseballBat")
            objeto = ItemBase.Cast(bot.GetInventory().CreateAttachment(tipo));
        if (!objeto)
            return false;
        if (tipo == "Canteen" || tipo == "WaterBottle")
        {
            objeto.SetLiquidType(LIQUID_WATER);
            objeto.SetQuantityMax();
            objeto.RemoveAllAgents();
        }
        Edible_Base carne = Edible_Base.Cast(objeto);
        if (carne && carne.IsMeat())
        {
            if (carne.GetFoodStage())
            {
                carne.ChangeFoodStage(FoodStageType.DRIED);
                carne.ResetCookingTime();
            }
            if (!carne.IsFoodDried())
            {
                GetGame().ObjectDelete(carne);
                return false;
            }
        }
        m_MongeRecientes.Insert(tipo);
        if (m_MongeRecientes.Count() > 12)
            m_MongeRecientes.RemoveOrdered(0);
        return true;
    }

    void MongeAbastecer(eAIBase bot)
    {
        array<EntityAI> bolsas = new array<EntityAI>;
        MongeBolsas(bot, bolsas);
        if (!bolsas.Count())
        {
            Print("[MongeBotin] Sin capacidad");
            return;
        }
        int extras = 0;
        int balas = 0;
        int propia = 0;
        int municion = Math.RandomInt(0, 100);
        Magazine reserva;
        if (municion < 70)
        {
            reserva = MongeReservaPropia(bot, bolsas);
            if (reserva)
                propia = 1;
        }
        if (!reserva && municion < 95)
        {
            TStringArray calibres = {"Ammo_22","Ammo_380","Ammo_9x19","Ammo_45ACP","Ammo_357","Ammo_545x39","Ammo_556x45","Ammo_762x39","Ammo_308Win","Ammo_762x54","Ammo_9x39","Ammo_12gaPellets","Ammo_12gaSlug"};
            reserva = MongeMunicion(bolsas, calibres[calibres.GetRandomIndex()]);
        }
        if (reserva)
        {
            extras++;
            balas = reserva.GetAmmoCount();
        }

        TStringArray lote = {
            "TunaCan","SardinesCan","PeachesCan","SpaghettiCan","BakedBeansCan","DogFoodCan","CatFoodCan","BrisketSpread","Pate","Pajka","PorkCan","TacticalBaconCan",
            "Honey","Zagorky","ZagorkyChocolate","ZagorkyPeanuts","Crackers","SaltyMix","Marmalade","Rice","PowderedMilk",
            "Apple","Plum","Pear","GreenBellPepper","Tomato","Zucchini","Potato","BoletusMushroom",
            "CowSteakMeat","BoarSteakMeat","DeerSteakMeat","GoatSteakMeat","PigSteakMeat",
            "Canteen","WaterBottle","SodaCan_Kvass","SodaCan_Cola","SodaCan_Pipsi","SodaCan_Spite",
            "SewingKit","DuctTape","LeatherSewingKit","WeaponCleaningKit","EpoxyPutty","Wrench","BaseballBat",
            "BandageDressing","DisinfectantAlcohol","DisinfectantSpray","IodineTincture","Heatpack","Rag","PurificationTablets","VitaminBottle",
            "HuntingKnife","Compass","Flashlight","Rope","CanOpener","Matchbox","Battery9V","PetrolLighter","ChernarusMap","KitchenKnife","Binoculars"
        };
        foreach (string reciente: m_MongeRecientes)
        {
            int previo = lote.Find(reciente);
            if (previo >= 0)
                lote.Remove(previo);
        }
        int objetivo = 1;
        if (Math.RandomInt(0, 100) < 10)
            objetivo++;
        int colocados = 0;
        for (int intento = 0; intento < 4 && colocados < objetivo && lote.Count() > 0; intento++)
        {
            int indice = lote.GetRandomIndex();
            string tipo = lote[indice];
            lote.Remove(indice);
            if (MongeHallazgo(bot, bolsas, tipo))
            {
                colocados++;
                extras++;
                Print("[MongeBotin] Hallazgo " + tipo);
            }
        }
        Print("[MongeBotin] Extras " + extras.ToString() + " Cartuchos " + balas.ToString() + " Propia " + propia.ToString());
    }
