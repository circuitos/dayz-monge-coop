    // El evento de personaje nuevo termina después del equipo de misión o del preset nativo.
    override PlayerBase OnClientNewEvent(PlayerIdentity identity, vector pos, ParamsReadContext ctx)
    {
        PlayerBase humano = super.OnClientNewEvent(identity, pos, ctx);
        if (identity && humano && humano.GetIdentity() && !humano.IsAI())
            MongeAtajos(humano);
        return humano;
    }

    int MongeTecla(EntityAI objeto)
    {
        string tipo = objeto.GetType();
        if ((tipo.IndexOf("Knife") >= 0 && !Clothing.Cast(objeto)) || tipo.IndexOf("Machete") >= 0)
            return 1;
        if (Pistol_Base.Cast(objeto) || Magnum_Base.Cast(objeto) || UMP45_Base.Cast(objeto) || MP5K_Base.Cast(objeto) || CZ61_Base.Cast(objeto) || PP19_Base.Cast(objeto) || PM73Rak_Base.Cast(objeto) || MP18_Base.Cast(objeto))
            return 2;
        if (Weapon_Base.Cast(objeto))
            return 3;
        if (tipo == "BandageDressing")
            return 4;
        if (tipo == "Compass" || tipo == "OrienteeringCompass")
            return 5;
        if (tipo == "GPSReceiver")
            return 6;
        if (tipo == "Canteen")
            return 8;
        if (tipo == "Honey" || tipo == "TunaCan" || tipo == "TacticalBaconCan" || tipo.IndexOf("Zagorky") == 0 || tipo == "BakedBeansCan" || tipo == "PeachesCan" || tipo == "SardinesCan" || tipo == "SpaghettiCan" || objeto.IsFood())
            return 7;
        if (objeto.IsMeleeWeapon() || tipo == "Hatchet")
            return 1;
        return 0;
    }

    void MongeAtajos(PlayerBase humano)
    {
        array<EntityAI> objetos = new array<EntityAI>;
        humano.GetInventory().EnumerateInventory(InventoryTraversalType.PREORDER, objetos);
        array<EntityAI> barra = new array<EntityAI>;
        barra.Resize(8);
        foreach (EntityAI objeto: objetos)
        {
            if (!objeto || objeto == humano || objeto.IsRuined())
                continue;
            int tecla = MongeTecla(objeto);
            if (tecla < 1)
                continue;
            if (!barra[tecla - 1] || (tecla == 1 && objeto.GetType().IndexOf("Knife") >= 0) || objeto.GetType().IndexOf("Zagorky") == 0)
                barra[tecla - 1] = objeto;
        }
        int enviados = 0;
        int huecos = humano.GetQuickBarSize();
        for (int i = 0; i < 8 && i < huecos; i++)
        {
            EntityAI elegido = barra[i];
            if (elegido)
            {
                humano.SetQuickBarEntityShortcut(elegido, i);
                enviados++;
            }
        }
        Print("[MongeAtajos] Solicitudes " + enviados.ToString() + " de 8. Huecos " + huecos.ToString());
    }
