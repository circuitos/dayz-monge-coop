    // Solo IA de las patrullas marcadas por el panel. Las referencias a entidades son débiles.
    ref array<eAIBase> m_MongeRevisados = new array<eAIBase>;

    override void OnInit()
    {
        super.OnInit();
        GetGame().GetCallQueue(CALL_CATEGORY_GAMEPLAY).CallLater(MongePatrullas, 1000, true);
    }

    override void OnMissionFinish()
    {
        GetGame().GetCallQueue(CALL_CATEGORY_GAMEPLAY).Remove(MongePatrullas);
        super.OnMissionFinish();
    }

    void MongePatrullas()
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
            eAIGroup grupo = bot.GetGroup();
            if (!grupo || grupo.GetName().IndexOf("Monge112_") != 0)
                continue;
            m_MongeRevisados.Insert(bot);
            MongeAbastecer(bot);
            lote++;
            if (lote >= 4)
                break;
        }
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
        if (capacidad - usadas < 12 && !bot.FindAttachmentBySlotName("Back"))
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

        ItemBase bebida = MongeGuardar(bolsas, "Canteen");
        if (!bebida)
            bebida = MongeGuardar(bolsas, "WaterBottle");
        if (bebida)
        {
            bebida.SetLiquidType(LIQUID_WATER);
            bebida.SetQuantityMax();
            bebida.RemoveAllAgents();
        }
        else
            Print("[MongeBotin] Sin hueco para agua");

        TStringArray comida = {"TunaCan","SardinesCan","Zagorky","PeachesCan","Honey","SpaghettiCan","BakedBeansCan"};
        if (!MongeGuardar(bolsas, comida[comida.GetRandomIndex()]))
        {
            if (!MongeGuardar(bolsas, "Zagorky"))
                Print("[MongeBotin] Sin hueco para comida");
        }

        TStringArray utiles = {"SewingKit","DuctTape","ChernarusMap","Rope","HuntingKnife","Compass","Flashlight","BandageDressing","LeatherSewingKit","Hatchet","Wrench","CanOpener","SodaCan_Kvass","WeaponCleaningKit","DisinfectantSpray","Binoculars","Heatpack","KitchenKnife","Matchbox","Battery9V","PurificationTablets","Rag","PetrolLighter","TunaCan","SardinesCan","BakedBeansCan","PeachesCan","Zagorky","SpaghettiCan"};
        TStringArray pequenos = {"Battery9V","Rag","Matchbox","Zagorky","BandageDressing","Heatpack"};
        int objetivo = Math.RandomIntInclusive(50, 65);
        for (int i = 0; i < 64; i++)
        {
            usadas = MongeOcupado(bolsas, capacidad);
            if (i > 0 && usadas * 100 >= capacidad * objetivo)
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
