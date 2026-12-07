# Architecture 01 : WeatherState, Lune et Soleil (Unity 6 + URP)

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.

> **Statut : spec d'implémentation, brouillon du 29 nov. 2026 (Europe/Zurich).** Rien n'est construit, déployé, acheté ni publié. Elle met en forme la décision de JD du 28 nov. 2026, 22:49 (météo réelle via MET Norway, Lune et Soleil calculés localement, ville au choix, repli simulé) et la section 7 de [`decisions_brainstorm.md`](../plan/decisions_brainstorm.md). Moteur : **Unity 6 + URP** (JD, t652u, 7 déc. 2026 ; URP déjà choisi le 29 nov., 01:52 ; HDRP t623u du 6 déc. remplacé).
>
> **Étiquettes** : **[SOURCE]** lu sur une page officielle le 29 nov. 2026 ; **[PROPOSITION]** choix de ma part, à valider ; **[À VÉRIFIER]** non confirmé ; **[À JD]** décision ou information que seul JD peut donner. Aucun chiffre de performance n'est mesuré.

## 0. Ce que ce document ne décide pas

- **L'hébergement du proxy** (coût, fournisseur) reste à JD. Le contrat de la §3 est indépendant de l'hébergeur.
- **Le contact public du `User-Agent`** (e-mail ou site) est à fournir par JD (§3.4).
- **Les conditions de MET Norway** doivent être lues et acceptées **par un humain responsable** : leurs conditions d'utilisation l'exigent pour les outils d'IA (« must be read, understood and accepted by a human in authority ») et leur demandent de ne pas envoyer de courriels générés par IA [SOURCE : `api.met.no/doc/TermsOfService`, révision du 5 nov. 2026]. **Aucun courriel ni inscription à leur liste ne sont faits par nous.**

## 1. Vue d'ensemble

```
 Client Unity (Steam / Android)                 Proxy météo (à nous)             MET Norway
 ┌──────────────────────────────────────┐       ┌───────────────────────┐       ┌──────────────────┐
 │ CityBook (liste de villes embarquée) │       │ GET /v1/weather       │──────▶│ Locationforecast │
 │ WeatherService ─▶ WeatherState ──────┼──────▶│  cache par maille     │       │ 2.0 /complete    │
 │ AstroService (Astronomy Engine) ─────┤ HTTPS │  jamais de log        │◀──────│ Expires, If-Mod. │
 │ SimulatedWeather (repli)             │◀──────│  état normalisé       │       └──────────────────┘
 │ WeatherPresenter ─▶ effets visuels   │       └───────────────────────┘
 └──────────────────────────────────────┘
```

Principes :
1. **`WeatherState` est indépendant du fournisseur.** Le jeu ne connaît ni MET ni ses codes.
2. **Soleil et Lune ne viennent jamais du réseau.** Ils sont calculés dans le client à partir de la date, de l'heure UTC et du lieu.
3. **Trois modes** (réglage de la couche explicite) : `Simulated` (aucune ville), `LocalSky` (ville choisie, météo simulée, Soleil et Lune réels), `Live` (ville choisie et opt-in, météo réelle). Le mode par défaut est `Simulated`.
4. **Jamais d'écran d'erreur** : toute panne dégrade vers `Simulated` sans message technique (spec §7.10, « Apot toujours vivante »).
5. **Apot ne quitte jamais le grenier** : la météo n'existe que par les fenêtres, le velux, le son et les réactions d'Apot.

## 2. Modèle de données (C#)

Assembly `Apot.Weather` (voir [03](03-squelette-projet-unity.md), §2). Types purs, sans dépendance à UnityEngine, testables en EditMode.

```csharp
namespace Apot.Weather
{
    public enum SkyCondition : byte { Clear, Cloudy, Rain, Snow, Fog, Thunderstorm } // les 6 états du brainstorm §7
    public enum PrecipKind  : byte { None, Rain, Sleet, Snow }
    public enum StateSource : byte { Live, CachedLive, Simulated }
    public enum WeatherMode : byte { Simulated, LocalSky, Live }

    /// <summary>État météo normalisé. Aucune donnée propre à un fournisseur.</summary>
    [System.Serializable]
    public struct WeatherState
    {
        public int         SchemaVersion;       // 1
        public SkyCondition Sky;                // état dominant, sert à choisir le fond de fenêtre
        public float       CloudCover;          // 0..1  (cloud_area_fraction / 100)
        public PrecipKind  Precip;
        public float       PrecipMmPerHour;     // >= 0 ; 0 si absent
        public float       WindSpeedMs;         // >= 0
        public float       WindFromDeg;         // 0..360, d'où vient le vent
        public float       GustMs;              // 0 si absent
        public float       TemperatureC;
        public float       FogDensity;          // 0..1  (fog_area_fraction / 100, ou dérivé de Sky)
        public float       ThunderChance;       // 0..1
        public StateSource Source;
        public long        ValidFromUtcUnix;    // début de validité de CET état
        public long        ValidUntilUtcUnix;   // fin de validité
    }

    /// <summary>Soleil et Lune pour un lieu et un instant. Toujours calculés localement.</summary>
    [System.Serializable]
    public struct SkyBodies
    {
        public float SunAltitudeDeg, SunAzimuthDeg;     // azimut : 0 = nord, 90 = est
        public float MoonAltitudeDeg, MoonAzimuthDeg;
        public float MoonPhaseAngleDeg;                 // 0 nouvelle, 90 premier quartier, 180 pleine, 270 dernier quartier
        public float MoonIlluminatedFraction;           // 0..1
        public bool  MoonWaxing;                        // vrai si 0 <= angle < 180
        public DayPhase Phase;                          // dérivée de SunAltitudeDeg
    }

    public enum DayPhase : byte { Night, AstronomicalTwilight, NauticalTwilight, CivilTwilight, Day }
    // Night: alt < -18 ; Astro: [-18,-12) ; Nautical: [-12,-6) ; Civil: [-6,-0.833) ; Day: >= -0.833

    [System.Serializable]
    public struct City
    {
        public int    GeoNamesId;
        public string Name;           // nom affiché
        public string CountryCode;    // ISO 3166-1 alpha-2
        public float  Lat, Lon;       // degrés, précision d'origine
        public int    ElevationM;     // pour MET (altitude), arrondi à 50 m
        public string Tz;             // IANA, pour l'horloge locale d'affichage seulement
    }

    public interface IWeatherProvider    // implémenté par ProxyWeatherProvider et SimulatedWeatherProvider
    {
        System.Threading.Tasks.Task<WeatherForecast> GetAsync(CellKey cell, System.Threading.CancellationToken ct);
    }

    public readonly struct CellKey { public readonly short Lat10, Lon10; } // latitude et longitude en dixièmes de degré, p. ex. (465, 66)

    [System.Serializable]
    public struct WeatherForecast { public WeatherState Now; public WeatherState[] Hourly; /* 24 h minimum */ public long FetchedAtUtcUnix; public long ExpiresAtUtcUnix; }
}
```

**Règles de validité** (testées, §9) : `CloudCover`, `FogDensity`, `ThunderChance` dans [0,1] ; `WindFromDeg` dans [0,360[ ; aucune valeur NaN ni infinie ; `Sky` cohérent avec `Precip` (`Rain` exige `Precip` ∈ {Rain, Sleet} ; `Snow` exige `Snow` ; `Thunderstorm` exige `ThunderChance` ≥ 0,5).

## 3. Contrat du proxy MET Norway

### 3.1 Pourquoi un proxy est obligatoire
- MET demande que **les navigateurs et les applications mobiles ne l'appellent pas directement** mais passent par un proxy « backend for frontend » où l'on met en cache et où l'on ajoute l'identification [SOURCE : conditions d'utilisation, « Direct client-to-API connections »].
- Si un client appelle l'API directement, **l'adresse IP du joueur et les coordonnées sont conservées dans leurs journaux** ; MET recommande un proxy pour garantir l'anonymat [SOURCE : « Personal data »].
- Le proxy masque aussi le fournisseur : un autre fournisseur peut le remplacer sans mise à jour du jeu.

### 3.2 Endpoints du proxy (notre contrat)

Base : `https://<hôte à fixer [À JD]>/v1`. Tout en HTTPS. JSON UTF-8. Les réponses sont compressées (gzip) si le client l'accepte.

| Méthode et chemin | Rôle | Paramètres | Réponses |
|---|---|---|---|
| `GET /v1/weather` | État actuel et 24 prochaines heures pour une **maille** | `lat10` (entier, latitude en dixièmes de degré, −900..900), `lon10` (entier, −1800..1800), `alt` (entier, mètres, optionnel, arrondi à 50) | `200` corps ci-dessous ; `304` si `If-None-Match` correspond ; `400` paramètre invalide ; `429` limite ; `503` source indisponible **sans cache utilisable** |
| `GET /v1/health` | Sonde de disponibilité | aucun | `200 {"ok":true}` ; ne révèle aucun compteur par utilisateur |

**Le client n'envoie jamais de coordonnées précises** : seulement la maille (0,1°, soit environ 11 km en latitude) [décision brainstorm §7]. Le client n'envoie **aucun identifiant** (pas de compte, pas de jeton d'appareil) : la requête est anonyme.

Corps `200` :

```json
{
  "schema": 1,
  "cell": { "lat10": 465, "lon10": 66, "alt": 400 },
  "generatedAt": "2026-11-29T01:00:00Z",
  "expiresAt":   "2026-11-29T04:00:00Z",
  "now":    { "validFrom": "2026-11-29T01:00:00Z", "validUntil": "2026-11-29T02:00:00Z",
              "sky": "Cloudy", "cloudCover": 0.82, "precip": "None", "precipMmPerHour": 0,
              "windSpeedMs": 2.4, "windFromDeg": 250, "gustMs": 0,
              "temperatureC": 3.1, "fogDensity": 0.05, "thunderChance": 0 },
  "hourly": [ { "validFrom": "...", "validUntil": "...", "sky": "...", "..." : "..." } ],
  "attribution": "Data from MET Norway",
  "license": "CC BY 4.0"
}
```

Règles du corps : `hourly` contient **au moins 24 entrées** consécutives (une par heure) pour permettre au client de vivre hors ligne ; le proxy **ré-échantillonne** les pas de 6 h de MET en pas d'1 h (valeur constante sur le pas, `fogDensity` et `thunderChance` à 0 si absents). En-têtes : `ETag`, `Cache-Control: public, max-age=<secondes jusqu'à expiresAt, plafonné à 3600>`.

### 3.3 Appel amont : MET Locationforecast 2.0

- Requête : `GET https://api.met.no/weatherapi/locationforecast/2.0/complete?lat=<LAT4>&lon=<LON4>&altitude=<ALT>` [SOURCE : documentation Locationforecast].
  - `complete` et non `compact`, parce que `fog_area_fraction` n'est dans la liste « compacte » qu'avec réserve **[À VÉRIFIER dans le swagger au moment de l'implémentation : `…/locationforecast/2.0/swagger`]** ; le proxy tolère l'absence de n'importe quel champ.
  - **Coordonnées tronquées à 4 décimales au maximum** (au-delà, MET répond `403 Forbidden` pour les nouveaux produits) [SOURCE]. Le proxy envoie le **centre de la maille**, p. ex. `lat=46.5000&lon=6.6000`, donc toujours ≤ 4 décimales.
  - `altitude` en mètres entiers (recommandé pour la température) ; arrondi à 50 m pour que des villes voisines partagent le cache.
- En-têtes : `User-Agent` (§3.4), `Accept-Encoding: gzip`, `If-Modified-Since: <Last-Modified précédent exact>` si on a déjà la ressource. **Jamais de `HEAD` suivi de `GET`** [SOURCE].
- Champs lus : `properties.timeseries[].data.instant.details` (`air_temperature`, `cloud_area_fraction`, `fog_area_fraction`, `wind_speed`, `wind_from_direction`, `wind_speed_of_gust`), `next_1_hours` (ou `next_6_hours` hors court terme) pour `symbol_code`, `details.precipitation_amount`, `details.probability_of_thunder`.

**Correspondance MET → `WeatherState`** (fonction pure, testée) :

| Source MET | Champ normalisé | Règle |
|---|---|---|
| `symbol_code` contenant `thunder` | `Sky = Thunderstorm` | prioritaire ; `ThunderChance = max(probability_of_thunder/100, 0,6)` si absent |
| `symbol_code` contenant `snow` | `Sky = Snow`, `Precip = Snow` | y compris `lightsnowshowers_*` |
| `symbol_code` contenant `sleet` | `Sky = Rain`, `Precip = Sleet` | |
| `symbol_code` contenant `rain` | `Sky = Rain`, `Precip = Rain` | y compris `*showers*` |
| `symbol_code` = `fog` **ou** `fog_area_fraction` ≥ 60 % | `Sky = Fog` | si pas de précipitation plus forte |
| `symbol_code` = `cloudy`, `partlycloudy_*` avec `cloud_area_fraction` ≥ 60 % | `Sky = Cloudy` | |
| sinon (`clearsky_*`, `fair_*`, nuages faibles) | `Sky = Clear` | |
| `cloud_area_fraction` | `CloudCover` | ÷ 100, borné [0,1] |
| `precipitation_amount` de `next_1_hours` | `PrecipMmPerHour` | mm par heure ; pour un pas de 6 h, ÷ 6 |
| `wind_speed`, `wind_from_direction`, `wind_speed_of_gust` | `WindSpeedMs`, `WindFromDeg`, `GustMs` | tels quels, 0 si absent |
| `air_temperature` | `TemperatureC` | tel quel |
| `fog_area_fraction` | `FogDensity` | ÷ 100 ; absent : 0,6 si `Sky = Fog`, sinon 0 |

Note : la faute de frappe officielle de MET (`lightssleetshowersandthunder`, `lightssnowshowersandthunder`) est couverte par les règles `contient` ci-dessus [SOURCE : documentation Locationforecast].

### 3.4 Identification (`User-Agent`)

- **Obligatoire**, avec le nom de l'application et **un moyen de nous contacter** ; les User-Agent vides ou génériques (`okhttp`, `Dalvik`, `Java`, etc.) reçoivent `403`, et **inventer une chaîne ou la rendre aléatoire est un abus qui mène à un bannissement permanent** [SOURCE].
- Format retenu : `ApotVivante/<version> <contact>` avec `<contact>` = **[À JD : e-mail ou site de contact public]**. Tant que JD ne l'a pas donné, **le proxy ne doit pas appeler MET** (le code refuse de démarrer en production sans cette valeur : critère d'acceptation A-W6).
- Le `User-Agent` est ajouté **par le proxy uniquement** ; le client Unity ne parle jamais à `api.met.no`.

### 3.5 Cache, fraîcheur et courtoisie envers MET

Règles de MET [SOURCE : conditions d'utilisation et documentation Locationforecast] :
1. **Ne jamais répéter une requête avant l'heure indiquée par l'en-tête `Expires`.**
2. **Intervalle minimal entre deux requêtes identiques : 30 minutes pour la région nordique, 3 heures pour le reste du monde.** Le plus long des deux délais (`Expires` ou minimum) s'applique.
3. Utiliser `If-Modified-Since` avec le `Last-Modified` **exact** de la réponse précédente (jamais un horodatage inventé ni futur).
4. **Moins de 20 requêtes par seconde au total** pour toute l'application, tous joueurs confondus.
5. **Ne pas lancer beaucoup de requêtes au même instant** (pas « toutes les heures pile ») : ajouter un délai aléatoire de quelques minutes.
6. Réponse `429` : réduire immédiatement le trafic ; réponse `203` : version dépréciée, **journaliser un avertissement** ; réponse `403` : alerte (identification ou coordonnées).

Mise en œuvre dans le proxy :
- **Clé de cache** : `(lat10, lon10, altBucket50)`.
- **Valeur** : la série complète MET normalisée, plus `Expires`, `Last-Modified`, `fetchedAt`.
- **Pas de tâche planifiée** : le rafraîchissement est **paresseux** (une requête cliente sur une maille expirée déclenche un appel amont). Cela évite le « dos d'âne » horaire et ne contacte MET que pour des mailles réellement utilisées. Un **délai aléatoire de 0 à 300 s** est ajouté avant l'appel amont lorsque la maille a expiré depuis moins d'une heure et qu'il existe une valeur périmée à servir pendant ce temps.
- **Un seul appel amont par maille à la fois** (*single-flight*) : les requêtes simultanées attendent le même résultat.
- **Délai minimal** : `minInterval = 30 min` si la maille est dans la **zone nordique conservatrice** `lat ∈ [54, 72]` et `lon ∈ [4, 32]` **[PROPOSITION : MET ne publie pas de polygone précis dans les pages lues ; en cas de doute, utiliser 3 h, ce qui reste conforme]**, sinon `3 h`. `nextAllowedFetch = max(Expires, fetchedAt + minInterval)`.
- **Pourquoi 3 h suffit** : la réponse MET contient déjà **neuf jours de prévision par pas d'une heure (court terme) puis de 6 h** ; le proxy sert « maintenant » en lisant la bonne ligne du cache, donc des données plus récentes ne sont pas nécessaires pour un ciel de jeu.
- **Plafond global** : jeton de 5 requêtes/s vers MET (marge sous 20/s), file d'attente au-delà.
- **Panne ou `429`/`5xx` de MET** : servir la dernière valeur en cache même périmée (jusqu'à 24 h), puis `503`. **Recul exponentiel** (1 min, 2, 4, … plafonné à 30 min) sur cette maille.
- **Compression** : gzip accepté et demandé ; suivre les redirections.
- **Aucun transport non chiffré** vers MET.

### 3.6 Vie privée : aucun journal

- **Aucun journal d'accès** sur le proxy ni sur le répartiteur de charge devant lui : pas de ligne par requête, pas d'IP, pas de paramètres, pas d'en-têtes.
- Seuls sont conservés, **en mémoire seulement**, des **compteurs agrégés sans dimension personnelle** : requêtes, hits de cache, codes de statut amont, latence. Aucune étiquette de métrique ne contient la maille ou l'IP.
- La limitation de débit par IP, si elle existe, vit **en mémoire volatile** (seau à jetons), jamais sur disque, et expire en moins d'une heure.
- Le proxy ne reçoit **ni compte, ni identifiant, ni ville** : seulement une maille de 0,1° et une altitude arrondie.
- La ville choisie par le joueur est stockée **localement dans le client** seulement (§4). Elle n'est envoyée à aucun serveur de jeu et **ne figure pas dans le contexte donné au LLM** sauf si le joueur l'a apprise à Apot comme souvenir (voir [04](04-comportement-apot-llm-memoire.md), §6).
- Mentions à prévoir dans la politique de confidentialité (texte légal à faire écrire par un juriste suisse, décisions_brainstorm §9 n° 12) : la maille arrondie est envoyée au proxy ; MET ne voit que l'adresse du proxy.

## 4. Choix de la ville (pas de GPS)

- **Aucune permission de localisation** (ni Android ni Steam). C'est la décision retenue.
- **Liste embarquée dans le jeu** : fichier `StreamingAssets/cities.bin` généré à partir de **GeoNames « cities15000 »** (villes de plus de 15 000 habitants) **[À VÉRIFIER : licence CC BY 4.0 de GeoNames relue le jour de l'import, avec mention à ajouter aux crédits]**. Une **recherche locale** (préfixe, insensible aux accents) ne contacte aucun serveur : taper un nom de ville n'envoie rien.
- Stockage local : `weather_prefs.json` dans le répertoire de données persistant du jeu (`Application.persistentDataPath`), champs `{ mode, cityGeoNamesId }`. Chiffrement non nécessaire (pas une donnée d'authentification) ; le **bouton « tout effacer »** de la couche explicite le supprime.
- Le client calcule la maille : `lat10 = round(lat * 10)`, `lon10 = round(lon * 10)`.
- **Opt-in** : passer de `Simulated` ou `LocalSky` à `Live` se fait dans les **réglages** (couche explicite, voir [02](02-couche-diegetique-sans-hud.md)), avec un texte clair : « Le jeu enverra à notre serveur une zone d'environ 11 km autour de ta ville, rien d'autre. » **[Texte exact à valider par JD et un juriste.]**
- **Aucune ville choisie** : `Simulated`, latitude par défaut **47° N** (Suisse, lieu de JD) **[PROPOSITION]** ; l'horloge est celle de l'appareil.

## 5. Soleil et Lune : Astronomy Engine en C#

- **Bibliothèque** : Astronomy Engine de Don Cross, **licence MIT** (© 2019-2025, relue le 29 nov. 2026), C# ciblant .NET Standard 2.0. Précision visée : ± 1 minute d'arc [SOURCE : `cosinekitty/astronomy`, README C#].
- **Intégration Unity** : on ne passe pas par NuGet (non natif dans Unity). On **copie le fichier source unique `astronomy.cs`** (méthode prévue par le README C# : « copying the source file `astronomy.cs` into your own project ») dans un **paquet embarqué** `Packages/com.apot.thirdparty.astronomyengine/` avec son `LICENSE`, son `package.json` et un `.asmdef` `Apot.ThirdParty.AstronomyEngine`. La version copiée (hash du commit amont) est notée dans `THIRD_PARTY.md`. **Mention MIT dans l'écran des crédits.**
- **Classe `AstroService`** (assembly `Apot.Weather`) :

```csharp
public sealed class AstroService
{
    // Appelle uniquement : Astronomy.Equator, Astronomy.Horizon, Astronomy.MoonPhase,
    // Astronomy.Illumination, Astronomy.SearchRiseSet, Astronomy.SearchMoonQuarter.
    public SkyBodies Compute(System.DateTime utcNow, double latDeg, double lonDeg, double elevM);
    public (System.DateTime? rise, System.DateTime? set) SunEvents (System.DateTime utcDay, double lat, double lon, double elevM);
    public (System.DateTime? rise, System.DateTime? set) MoonEvents(System.DateTime utcDay, double lat, double lon, double elevM);
    public System.DateTime NextQuarter(System.DateTime utcNow, out int quarter0to3);
}
```

  - Observateur : `new Observer(lat, lon, elevM)`. Instant : `new AstroTime(DateTime)` en **UTC**.
  - Position : `Astronomy.Equator(body, time, observer, EquatorEpoch.OfDate, Aberration.Corrected)` puis `Astronomy.Horizon(time, observer, ra, dec, Refraction.Normal)` pour l'azimut (0 = nord, 90 = est) et la hauteur.
  - Phase : `Astronomy.MoonPhase(time)` (degrés de longitude écliptique, 0 à 360) = `MoonPhaseAngleDeg` ; fraction éclairée : `Astronomy.Illumination(Body.Moon, time).phase_fraction`.
  - Lever et coucher : `Astronomy.SearchRiseSet(body, observer, Direction.Rise | Direction.Set, startTime, limitDays: 1)` ; **retourne `null` si aucun événement** (nuit polaire ou jour polaire) : le code doit gérer `null`.
  - Cadence de calcul : **toutes les 30 secondes de temps de jeu** pour les positions (coût négligeable, jamais dans `Update`) ; lever et coucher recalculés **une fois par jour local et à chaque changement de ville**.
  - Pas d'allocation par image : `Compute` n'est pas appelé dans `Update`, il est appelé par un `Coroutine`/`Awaitable` à 30 s.
- **Horloge** : le jeu lit l'heure **UTC** de l'appareil. Une horloge d'appareil fausse fausserait le ciel ; ce n'est pas bloquant (pas de triche possible avec l'économie, qui est côté serveur). Aucun serveur de temps n'est interrogé.
- **Heure du ciel contre heure de l'appareil** [PROPOSITION, à valider] : lorsqu'une ville est choisie, **le ciel d'Apot suit le Soleil de cette ville** (`DayPhase` calculée), et c'est ce ciel qui pilote ses routines (sommeil la nuit). Sinon, ses routines suivent l'horloge locale de l'appareil. Question ouverte pour JD : un joueur qui choisit une ville à l'autre bout du monde voit Apot dormir pendant son jour.

## 6. Repli hors ligne : météo simulée

`SimulatedWeatherProvider` est **déterministe** : même graine, même résultat, ce qui rend les tests reproductibles et évite que deux lancements successifs donnent un ciel différent.

- **Entrées** : date UTC, latitude (hémisphère et bande), heure locale de ville, graine = `hash(jour UTC, maille ou « 0 »)`.
- **Saison** : `season = f(dayOfYear, signe de la latitude)` ; en hiver aux latitudes ≥ 35° la probabilité de `Snow` augmente si la température simulée < 1 °C.
- **Température simulée** : `T(day, hour, lat) = Tmoy(lat) + A_saison(lat)·cos(2π(day − dayPic)/365.25) + A_jour·cos(2π(hour − 15)/24) + bruit(graine)`, avec `Tmoy`, `A_saison`, `A_jour` dans une table par bande de latitude (0–15, 15–30, 30–45, 45–60, 60+) **[HYPOTHÈSE : valeurs à régler à l'œil, pas à la mesure]**.
- **État** : chaîne de Markov à six états sur des pas de 3 heures, matrice de transition par saison, graine par jour. Durée moyenne d'un état : plusieurs heures, jamais de flashs.
- **Toujours plausible** : jamais de neige au-dessus de 4 °C, jamais d'orage avec `CloudCover` < 0,6, brouillard surtout en soirée et au matin.
- **Soleil et Lune restent réels** dans tous les modes dès qu'une ville est choisie (mode `LocalSky`), et approchés sur la latitude par défaut sinon.
- **Transitions** : à tout changement de source (`Live` → `Simulated` par panne), le client **fond** l'ancien état vers le nouveau sur 20 s ; il n'y a **aucun message d'erreur**.
- **Stockage du dernier `WeatherForecast` reçu** dans `weather_cache.json` (local). Au démarrage hors ligne : si `ExpiresAt + 24 h` n'est pas dépassé, on **continue de jouer la série horaire reçue** ; sinon `Simulated`.

## 7. Cycle de vie côté client

`WeatherService` (MonoBehaviour dans la scène persistante) :

| État | Entrée | Action | Sortie |
|---|---|---|---|
| `Idle` | mode `Simulated` ou `LocalSky` | utilise `SimulatedWeatherProvider` | passage à `Fetching` si mode `Live` |
| `Fetching` | mode `Live`, cache périmé ou absent | `GET /v1/weather?...` avec délai d'attente 8 s, un seul essai | `Live` si `200` ; `Backoff` sinon |
| `Live` | `200` reçu | `Now` = ligne courante de `Hourly`, avance chaque heure ; rafraîchit à `ExpiresAt` | `Fetching` à l'expiration |
| `Backoff` | échec réseau, `429`, `5xx` | attente 5 min puis 15, 30, 60 (jamais plus fréquent), `Source = CachedLive` ou `Simulated` | `Fetching` |

Règles :
- **Pas de requête** tant que l'application n'est pas au premier plan (exigence de MET pour les mobiles : « must not retrieve new data as long as the application is not in use ») [SOURCE].
- **Pas de requête** à chaque changement d'écran ni de position : la ville ne change que par réglage.
- **Une seule requête** à la reprise après mise en veille longue si la prévision en mémoire est périmée.
- Pas de réessai en boucle ; un `429` ou un `403` met `Live` en pause pour 1 h.

## 8. Correspondance vers les effets visuels et sonores

Tous les effets sont pilotés par **trois entrées** : `WeatherState`, `SkyBodies` et le **palier de qualité** ([03](03-squelette-projet-unity.md), §4). Un composant `WeatherPresenter` lit ces entrées et écrit sur des **paramètres** (`MaterialPropertyBlock` ou `VisualEffect` exposed properties), jamais l'inverse.

### 8.1 Fond de fenêtre et velux
- Le monde dehors est une **image ou une vidéo en boucle** derrière chaque vitre (règle de production, first-10-minutes §1.7), pas un monde 3D.
- **Clé de sélection** : `(DayPhase regroupée en Dawn/Day/Dusk/Night, SkyCondition)` = 4 × 6 = **24 variantes par fenêtre** au maximum. Les ciels sont **cuits** par Bender (Cycles CPU, ciel de Nishita, deux couches de nuages en carte ; brainstorm §7).
- Transition entre deux variantes : fondu enchaîné de 6 s (`_Blend` 0..1) ; ne jamais couper net.
- Le **velux** utilise le même ensemble, avec un décalage d'orientation fixe.

### 8.2 Pluie sur la vitre et sur le velux
- Un shader de gouttes (Shader Graph, URP) sur le matériau de la vitre, exposé : `_RainAmount` (0..1), `_DropSpeed`, `_Fog` (buée), `_Frost` (givre).
- `_RainAmount = clamp(PrecipMmPerHour / 4, 0, 1)` pour `Rain` ; `Sleet` = 0,5 × ce calcul + `_Frost` 0,2 ; `Snow` : pas de gouttes, flocons (§8.4) et `_Frost = smoothstep(2, −3, TemperatureC)`.
- `_Fog` (buée intérieure) = `smoothstep(10, 2, TemperatureC)` si la pièce est chauffée et qu'une tasse fume : **[PROPOSITION]**, détail laissé à Bender.
- **Son** : couche de pluie `rain_loop` (CC0) avec volume = `_RainAmount`, filtrée en passe-bas si une fenêtre est fermée ; le **velux** est plus fort que la fenêtre ; l'orage déclenche un `thunder_oneshot` espacé aléatoirement (§8.5).

### 8.3 Lumière
- **Soleil** : une `Directional Light` principale dont la rotation vient de `SunAzimuthDeg` et `SunAltitudeDeg`, décalée par `GrenierOrientationDeg` (orientation du grenier, **[À FIXER avec Bender : non défini dans la liasse `docs/design/grenier/`]**).
  - Intensité = `Evaluate(SunAltitudeDeg)` (courbe), multipliée par `(1 − 0,75·CloudCover)` ; teinte par température de couleur (≈ 2 000 K à l'aube/crépuscule, ≈ 6 500 K à midi).
  - **Sous l'horizon** : intensité 0, la `Directional Light` est désactivée.
- **Lune** : seconde `Directional Light` faible à la hauteur de la Lune, **uniquement quand** `MoonAltitudeDeg > 0` et `Phase` ≠ `Day` ; intensité = `MoonIlluminatedFraction × (1 − CloudCover)` × facteur d'art. **Le rayon de lune** (une signature du grenier, plan « Étape en cours », point 1) est un **cône de lumière en carte** aligné sur la même direction, donc le rayon change vraiment de place d'une nuit à l'autre.
- **Éclairage global** : la scène est cuite (`Lightmap` du salon) pour **un** éclairage de référence ; le temps réel ne fait que **moduler** (intensité du ciel, teinte ambiante via `RenderSettings.ambientLight`/Skybox, sonde de réflexion à deux états jour/nuit). **Aucune GI temps réel** (pas de Enlighten ni GI dynamique) : décision d'architecture pour tenir le Fold **[HYPOTHÈSE à confirmer par l'essai de performance]**.
- **Foudre** : un flash = pic d'intensité de la lumière du ciel (0 → 1 → 0,2 → 0 en 220 ms) puis tonnerre retardé de 0,5 à 4 s.

### 8.4 Neige, vent, rideaux
- Flocons : `VisualEffect` (VFX Graph) ou `ParticleSystem` selon le palier ; taux = `PrecipMmPerHour × 80` flocons/s plafonné par le palier (haut : 600, bas : 150 **[HYPOTHÈSE]**).
- **Vent** : `WindSpeedMs` pilote l'amplitude des **rideaux rouges**, du **cordon de fenêtre**, des sapins en boucle derrière la vitre (vitesse de lecture 0,7× à 1,6×) et un sifflement de vent (`wind_loop`, volume = `smoothstep(2, 14, WindSpeedMs)`).

### 8.5 Brouillard : deux paliers
- **Palier haut (Steam/Deck, PC)** : brouillard exponentiel URP + **brume volumétrique optionnelle** (dépôt MIT C17 `Unity-URP-Volumetric-Light`, copie figée en dépôt privé) **seulement si l'essai de performance montre de la marge** (décisions_brainstorm §2). Budget indicatif de Bender : ≤ 2 ms [E, non mesuré].
- **Palier bas (Fold)** : **fausses brumes** : brouillard exponentiel URP + cartes de lumière + particules de poussière + vapeur du mug. Budget indicatif : ≤ 1 ms, désactivable [E, non mesuré].
- Densité commune : `RenderSettings.fogDensity = lerp(0.002, 0.03, FogDensity)` (**[HYPOTHÈSE]**, à régler à l'œil) ; la brume **dehors** (carte derrière la vitre) suit `FogDensity` aussi.
- **Les deux paliers lisent le même `FogDensity`** : seul le rendu change, jamais la donnée.

### 8.6 Réactions d'Apot (couche 0, sans coût)
Table lue par la machine à états ([04](04-comportement-apot-llm-memoire.md), §2) :

| Condition | Réaction d'Apot |
|---|---|
| `Precip = Rain` et `PrecipMmPerHour > 0,5` | capuche relevée près d'une fenêtre ouverte, regarde la vitre |
| `Precip = Snow` | tire la langue, colle ses mains à la vitre |
| `Sky = Thunderstorm` | sursaute au tonnerre, se cache sous le plaid (réutilise la cachette existante) |
| `Sky = Fog` | murmure, regarde moins loin (regard bas) |
| `WindSpeedMs > 10` | cordons de capuche agités, frisson |
| `DayPhase = Night` et lune pleine (`MoonIlluminatedFraction > 0,9`) | s'assoit sous le velux (si la lumière y tombe) |
| `TemperatureC < 0` | enroule la couverture |

Aucune de ces réactions n'appelle un modèle de langage.

## 9. Critères d'acceptation

| # | Critère | Méthode |
|---|---|---|
| A-W1 | `AstroService.Compute` pour **Zurich (47,3769 N ; 8,5417 E ; 408 m), 2026-11-29 00:00 UTC** : fraction éclairée de la Lune **0,744 ± 0,005**, angle de phase **240,9° ± 0,5°** ; Lune à 37,8° de hauteur et 103,2° d'azimut **± 0,3°** ; lever du Soleil **06:49 UTC ± 2 min**, coucher **15:38 UTC ± 2 min** ; **dernier quartier le 2026-12-01 à 06:09 UTC ± 2 min** | Test EditMode. **Valeurs de référence calculées le 29 nov. 2026 avec le port Python officiel de la même bibliothèque** (`astronomy-engine`) ; à recontrôler contre une source indépendante (p. ex. almanach) avant de s'y fier comme « vérité » |
| A-W2 | Latitude 78° N, solstice d'hiver : `SearchRiseSet` renvoie `null` sans exception ; le jeu affiche une nuit continue | Test EditMode |
| A-W3 | Correspondance MET : un jeu de **12 réponses JSON de référence** (clair, nuageux, pluie, averses, neige, neige mêlée de pluie, brouillard, orage, rafales, +60 h sans `fog_area_fraction`, ciel mondial sans `probability_of_thunder`, `symbol_code` avec la faute de frappe officielle) produit les `WeatherState` attendus | Test EditMode, fixtures dans `Tests/Fixtures/met/*.json` |
| A-W4 | Aucun champ MET manquant ne lève d'exception ; valeurs hors bornes bornées ; aucun NaN | Test de propriété (500 entrées aléatoires) |
| A-W5 | Le proxy n'envoie **jamais** plus de 4 décimales à MET, ne répète pas une requête avant `max(Expires, minInterval)`, envoie `If-Modified-Since` exact, ne dépasse pas 5 requêtes/s amont, ne fait jamais de `HEAD` avant `GET` | Test d'intégration avec un faux MET qui enregistre les requêtes |
| A-W6 | Le proxy **refuse de démarrer en production** sans `User-Agent` de contact configuré, et ne l'invente pas | Test de démarrage |
| A-W7 | **Aucun journal** : après 10 000 requêtes de test, ni fichier ni sortie standard ne contient une IP, une maille ou un en-tête ; les métriques n'ont pas d'étiquette personnelle | Test d'intégration + relecture de la configuration du répartiteur |
| A-W8 | Hors ligne au démarrage avec un cache de moins de 24 h après son expiration : le jeu rejoue la série horaire ; au-delà : `Simulated`, **sans message d'erreur** | Test PlayMode (réseau coupé) |
| A-W9 | `SimulatedWeatherProvider` : même graine = même résultat sur 1 000 tirages ; jamais de `Snow` à plus de 4 °C ; jamais de `Thunderstorm` avec `CloudCover` < 0,6 ; durée moyenne d'un état ≥ 3 h | Test EditMode |
| A-W10 | Passage `Live` → `Simulated` : transition de 20 s, aucune frame sans ciel, aucun log d'erreur visible dans la build de production | Test PlayMode |
| A-W11 | Aucune requête réseau météo tant que le mode n'est pas `Live` ; aucune demande de permission de localisation dans le manifeste Android | Test PlayMode + inspection du manifeste fusionné (`aapt dump permissions`) |
| A-W12 | **Écran des crédits** : « Data from MET Norway » (CC BY 4.0, lien), Astronomy Engine (MIT), GeoNames (CC BY 4.0, si utilisé) | Revue manuelle |
| A-W13 | Au palier bas, `WeatherPresenter` + effets pluie/neige/brume coûtent **moins de 1,5 ms de CPU+GPU** sur le Fold, au palier haut **moins de 2,5 ms** sur le Deck | **À mesurer** dans le protocole de [03](03-squelette-projet-unity.md), §7 (seuils = **HYPOTHÈSE** de Bender, non mesurés) |

## 10. Livraison par étapes (aucune dépense)

1. `Apot.Weather` : types de §2, `AstroService`, `SimulatedWeatherProvider`, tests A-W1 à A-W4, A-W9. **Aucune dépendance réseau.**
2. `WeatherPresenter` avec ciel simulé et un fond de fenêtre provisoire ; mesures du palier bas.
3. `CityBook` et recherche locale ; mode `LocalSky`.
4. **Spec de proxy** (ce contrat) remise à E*NKI **si JD le demande**, puis implémentation et tests A-W5 à A-W7. **Hébergement : [À JD]** (coût, fournisseur, région UE/Suisse).
5. Mode `Live`, opt-in, crédits.

## 11. Points ouverts

- **[À JD]** hébergement du proxy ; contact public pour le `User-Agent` ; texte d'opt-in ; lecture et acceptation des conditions de MET par une personne responsable.
- **[À JD]** le ciel d'Apot suit-il la ville choisie ou l'horloge de l'appareil (§5) ?
- **[À Bender]** orientation du grenier par rapport au nord (`GrenierOrientationDeg`), position des fenêtres et du velux pour le rayon de lune.
- **Brouillard** : le résumé du brainstorm est désormais aligné sur la recommandation détaillée du §2 (fausses brumes au lancement, C17 optionnel si la mesure le permet). Cette spec suit cette lecture.
