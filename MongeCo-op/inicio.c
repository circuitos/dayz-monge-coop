class MongePunto
{
    float X;
    float Z;
    bool Anterior;
    bool Pendiente;
    ref array<string> Miembros = new array<string>;
};

// CUERPO
    // Solo se modifica la posición antes de CreatePlayer. La marca pertenece al mundo nuevo.
    ref array<string> m_MongeVistos = new array<string>;
    ref array<vector> m_MongePuestos = new array<vector>;
    int m_MongeTiempo;
    vector m_MongeCentro;
    bool m_MongeCerrado;

    vector MongeZona(vector original)
    {
        @ZONAS@
    }

    bool MongeLibre(vector p, bool regreso = false)
    {
        if (p[0] < 5 || p[2] < 5 || p[0] > @BORDE@ || p[2] > @BORDE@)
            return false;
        if (GetGame().SurfaceIsSea(p[0], p[2]) || GetGame().SurfaceIsPond(p[0], p[2]) || GetGame().GetWaterDepth(p) > 0)
            return false;
        if (EffectArea.s_Expansion_DangerousAreas && EffectArea.s_Expansion_DangerousAreas.IsPointInside(p))
            return false;
        vector normal = GetGame().SurfaceGetNormal(p[0], p[2]);
        if (normal[1] < 0.96)
            return false;
        AIWorld mundo = GetGame().GetWorld().GetAIWorld();
        PGFilter filtro = new PGFilter();
        filtro.SetFlags(PGPolyFlags.WALK, PGPolyFlags.DISABLED | PGPolyFlags.UNREACHABLE | PGPolyFlags.INSIDE | PGPolyFlags.SWIM | PGPolyFlags.SWIM_SEA, PGPolyFlags.NONE);
        vector suelo;
        if (!mundo || !mundo.SampleNavmeshPosition(p, 0.75, filtro, suelo))
            return false;
        foreach (vector puesto: m_MongePuestos)
        {
            if (!regreso && vector.Distance(puesto, p) < 5)
                return false;
        }
        array<Object> ignorar = new array<Object>;
        if (GetGame().IsBoxCollidingGeometry(p + "0 5.4 0", "0 0 0", "2.4 10 2.4", ObjIntersectGeom, ObjIntersectView, ignorar))
            return false;
        array<Object> cerca = new array<Object>;
        GetGame().GetObjectsAtPosition(p, 55, cerca, null);
        foreach (Object obj: cerca)
        {
            if (!obj || (obj.IsMan() && !obj.IsAlive()))
                continue;
            float metros = vector.Distance(obj.GetPosition(), p);
            if (obj.IsDayZCreature() || (obj.IsBuilding() && metros < 12))
                return false;
            if (obj.IsMan())
            {
                PlayerBase humano = PlayerBase.Cast(obj);
                if (!humano || !humano.GetIdentity() || metros < 5)
                    return false;
            }
        }
        return true;
    }

    ref MongePunto m_MongeOrigen;
    string m_MongeRuta = "$profile:@ORIGEN@";

    void MongeGuardarOrigen()
    {
        string error;
        if (!JsonFileLoader<MongePunto>.SaveFile(m_MongeRuta, m_MongeOrigen, error))
            Print("[MongeInicio] Error al guardar origen");
    }

    vector MongeRegreso(vector original)
    {
        for (int i = 0; i < 48; i++)
        {
            float paso = 0;
            if (i > 0)
                paso = Math.RandomFloat(5.1, 20);
            if (i >= 16)
                paso = Math.RandomFloat(20, 150);
            float angulo = Math.RandomFloat(0, 6.283185);
            float x = m_MongeOrigen.X + paso * Math.Cos(angulo);
            float z = m_MongeOrigen.Z + paso * Math.Sin(angulo);
            if (x < 5 || z < 5 || x > @BORDE@ || z > @BORDE@)
                continue;
            vector candidato = Vector(x, GetGame().SurfaceY(x, z) + 0.1, z);
            if (!MongeLibre(candidato, true))
                continue;
            if (m_MongeOrigen.Pendiente)
            {
                m_MongeOrigen.X = x;
                m_MongeOrigen.Z = z;
                m_MongeOrigen.Pendiente = false;
                MongeGuardarOrigen();
            }
            Print("[MongeInicio] Regreso aceptado a metros del origen " + paso.ToString());
            return candidato;
        }
        Print("[MongeInicio] Regreso sin puesto seguro. Nacimiento nativo.");
        return original;
    }

    vector MongeInicio(PlayerIdentity identity, vector original)
    {
        if (!identity)
            return original;
        string cuenta = identity.GetId();
        if (cuenta == "")
            return original;
        string marca = "$profile:@MARCA@";
        if (!m_MongeOrigen)
        {
            m_MongeOrigen = new MongePunto;
            if (!FileExist(marca) && FileExist(m_MongeRuta))
            {
                string error;
                MongePunto guardado;
                if (JsonFileLoader<MongePunto>.LoadFile(m_MongeRuta, guardado, error) && guardado && guardado.Miembros && guardado.X > 0 && guardado.X < @LADO@ && guardado.Z > 0 && guardado.Z < @LADO@)
                    m_MongeOrigen = guardado;
                else
                    Print("[MongeInicio] Error al leer origen");
            }
        }
        bool volver = @VOLVER@;
        if (volver && (m_MongeOrigen.Anterior || m_MongeOrigen.Miembros.Find(cuenta) >= 0))
            return MongeRegreso(original);
        if (m_MongeCerrado || m_MongeVistos.Find(cuenta) != -1 || m_MongeVistos.Count() >= 5)
            return original;

        int ahora = GetGame().GetTime();
        if (!m_MongeVistos.Count())
        {
            if (!FileExist(marca) || !DeleteFile(marca))
            {
                m_MongeCerrado = true;
                return original;
            }
            m_MongeTiempo = ahora;
            m_MongeCentro = MongeZona(original);
        }
        if (ahora < m_MongeTiempo || ahora - m_MongeTiempo > @ventana@ * 1000)
        {
            m_MongeCerrado = true;
            return original;
        }

        m_MongeVistos.Insert(cuenta);
        vector centro = m_MongeCentro;
        float radio = @radio@ - Math.Max(5.1, @distancia@);
        if (m_MongePuestos.Count())
        {
            centro = m_MongePuestos[0];
            radio = Math.Max(5.1, @distancia@);
        }
        for (int i = 0; i < 32; i++)
        {
            float angulo = Math.RandomFloat(0, 6.283185);
            float paso = radio;
            if (!m_MongePuestos.Count())
                paso = Math.RandomFloat(0, radio);
            float x = centro[0] + paso * Math.Cos(angulo);
            float z = centro[2] + paso * Math.Sin(angulo);
            if (x < 5 || z < 5 || x > @BORDE@ || z > @BORDE@)
                continue;
            vector candidato = Vector(x, GetGame().SurfaceY(x, z) + 0.1, z);
            if (MongeLibre(candidato))
            {
                m_MongePuestos.Insert(candidato);
                vector primero = m_MongePuestos[0];
                m_MongeOrigen.X = primero[0];
                m_MongeOrigen.Z = primero[2];
                m_MongeOrigen.Miembros.Insert(cuenta);
                MongeGuardarOrigen();
                Print("[MongeInicio] Puesto aceptado " + m_MongePuestos.Count().ToString());
                return candidato;
            }
        }
        if (!m_MongePuestos.Count())
            m_MongeCerrado = true;
        Print("[MongeInicio] Sin puesto libre. Se conserva el nacimiento nativo.");
        return original;
    }
