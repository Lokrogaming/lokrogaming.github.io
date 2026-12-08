# Konzept: Umbau von LOKRO zu React + JSX

Dieses Dokument beschreibt, wie die bestehende statische HTML/JS/CSS-Codebasis von LOKRO schrittweise in eine moderne React-Anwendung mit JSX überführt werden kann.

---

## 1. Ausgangslage

| Bereich | Heute (statisch) | Ziel (React) |
|---------|------------------|--------------|
| Build | Keiner (reine HTML-Dateien) | Vite |
| Framework | Vanilla JS (`assets/site.js`) | React 18/19 + JSX |
| Styling | `assets/site.css` + Tailwind CDN | Tailwind CSS (via PostCSS/Vite) |
| Routing | Mehrere `.html`-Dateien + Sprachordner (`/de/`, `/en/` …) | React Router DOM |
| i18n | Kopierte HTML-Dateien pro Sprache | i18next / react-i18next (oder einfacher Kontext) |
| State | `localStorage` direkt im JS | React Context / Zustand + Persistenz |
| Inhalte | `src/JSON/*.json` | Gleich bleiben, per `import` oder `fetch` |
| Hosting | GitHub Pages (statisch) | GitHub Pages (Vite-Build → `dist`) |

### Bestehende Seiten
Startseite, Bewerbung/Join, Hall of Fame, Changelog, Roadmap, Branding, Geburtstag (bd), Impressum, Datenschutz, Settings (Theme-Editor, Showcase, Import/Export), 404 — jeweils in 7 Sprachen (de, en, fr, it, es, tr, la).

### Bestehende Features (müssen migriert werden)
- Hell/Dark-Theme-Toggle
- Jahreszeiten-Theme mit fallenden Partikeln (Blätter, Schnee, Eis)
- Wetter-Easter-Egg (Open-Meteo API)
- Custom Theme Editor (Farben, Header-Shadow, Autor-Link, Vorschau)
- Theme-Import/Export & Showcase-Installation
- Reduced Motion (OS + Nutzer-Einstellung)
- Sprachumschalter mit persistierter Auswahl
- Bottom Navigation (mobil: Drawer) + Desktop-Nav
- Reveal-Animationen beim Scrollen (IntersectionObserver)
- Projekt-Filter, Akkordeons, Modale
- Partner-Ticker (endloser Scroll)
- Logo-Austausch je nach Helligkeit

---

## 2. Zielarchitektur

```
Vite + React 18/19
├── React Router DOM (routing mit Sprachpräfix)
├── Tailwind CSS (Utility-first, ersetzt Teile von site.css)
├── i18next + react-i18next (mehrsprachig)
├── Zustand oder React Context (globale State: Theme, Locale, Settings)
├── Lucide React (Icons, ersetzt inline SVGs schrittweise)
└── ESLint + Prettier (Code-Qualität)
```

**Design-Prinzip:** Bestehendes visuelle Identität (Space Grotesk, Inter, JetBrains Mono, Chamfer/Rounded Cards, Glassmorphism, Orb-Hintergründe) bleibt erhalten. Das alte `site.css` wird als Tailwind-Konfigurations-Erweiterung und als paar custom CSS-Dateien (für komplexe Animationen wie Schnee/Eis) überführt.

---

## 3. Vorgeschlagene Ordnerstruktur

```
lokro-dev/
├── vite.config.ts
├── tailwind.config.js
├── postcss.config.js
├── index.html                (Vite Entry, nur noch Shell)
├── public/
│   ├── assets/               (Bilder, Logos, Favicon)
│   ├── _redirects            (für GitHub Pages / alte URL-Redirects)
│   └── locales/
│       ├── de.json
│       ├── en.json
│       ├── fr.json
│       ├── it.json
│       ├── es.json
│       ├── tr.json
│       └── la.json
├── src/
│   ├── main.tsx              (React Entry)
│   ├── App.tsx               (Router + Provider)
│   ├── routes.tsx            (Route-Konfiguration)
│   ├── i18n.ts               (i18next Konfig)
│   ├── store/
│   │   ├── settingsStore.ts  (Zustand: locale, theme, seasonal, motion, customThemes)
│   │   └── persist.ts        (localStorage-Middleware)
│   ├── components/
│   │   ├── ui/               (Button, Card, Chip, Switch, Modal, Accordion, Badge, Scrollbar)
│   │   ├── layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   ├── BottomNav.tsx
│   │   │   ├── MobileNavDrawer.tsx
│   │   │   └── LangSwitch.tsx
│   │   ├── theme/
│   │   │   ├── ThemeToggle.tsx
│   │   │   ├── ThemeEditor.tsx
│   │   │   ├── ThemeGallery.tsx
│   │   │   ├── ColorField.tsx
│   │   │   └── ThemePreview.tsx
│   │   ├── seasonal/
│   │   │   ├── SeasonalAtmosphere.tsx   (Schnee/Eis/Blätter via CSS oder Canvas)
│   │   │   └── WeatherAtmosphere.tsx    (Open-Meteo)
│   │   ├── common/
│   │   │   ├── Reveal.tsx
│   │   │   ├── PartnerTicker.tsx
│   │   │   ├── Orb.tsx
│   │   │   └── HeaderGlow.tsx
│   │   └── forms/
│   │       └── ApplicationForm.tsx
│   ├── pages/
│   │   ├── Home.tsx
│   │   ├── Settings.tsx
│   │   ├── Join.tsx
│   │   ├── HallOfFame.tsx
│   │   ├── Changelog.tsx
│   │   ├── Roadmap.tsx
│   │   ├── Branding.tsx
│   │   ├── Birthday.tsx
│   │   ├── Impressum.tsx
│   │   ├── Datenschutz.tsx
│   │   └── NotFound.tsx
│   ├── data/
│   │   ├── showcase-themes.json
│   │   ├── changelog.json
│   │   ├── hall-of-fame.json
│   │   ├── roadmap.json
│   │   └── applications.json
│   ├── hooks/
│   │   ├── useTheme.ts
│   │   ├── useLocale.ts
│   │   ├── useReveal.ts
│   │   └── useMedia.ts
│   ├── lib/
│   │   ├── author.ts         (sanitizeUsername, buildAuthorUrl)
│   │   ├── colors.ts         (THEME_VARS, ORIGINAL_COLORS, hexLuminance)
│   │   └── utils.ts
│   └── types/
│       └── index.ts          (Theme, Settings, Author, etc.)
├── CONCEPT_REACT_MIGRATION.md
└── package.json
```

---

## 4. Komponenten-Design (Atomic-ish)

### 4.1 UI-Basis (`src/components/ui/`)
Shadcn-artige, reine Tailwind-Komponenten ohne Business-Logik:

```tsx
// src/components/ui/Button.tsx
interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'ghost' | 'outline';
  size?: 'sm' | 'md' | 'lg';
}
export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(({ className, variant = 'primary', ...props }, ref) => (
  <button ref={ref} className={cn(buttonBase, variants[variant], className)} {...props} />
));
```

### 4.2 Layout (`src/components/layout/`)
- `Header.tsx`: Fixed, Logo, Nav-Links, LangSwitch, ThemeToggle. Zustand-driven (dark/light).
- `Footer.tsx`: Links, Sprach-Chips, Theme-Author-Linie (wenn Custom Theme aktiv).
- `BottomNav.tsx`: Persistente mobile Nav, aktiv via `useLocation`.
- `MobileNavDrawer.tsx`: Überlay-Drawer für `< 768px`.

### 4.3 Theme-System (`src/components/theme/`)
Das Herzstück der App. Portiert die Logik aus `site.js` und `settings.html`:

- `ThemeEditor.tsx`: Farbeditor für alle 16 CSS-Variablen (`--bg`, `--fg`, `--accent` …), Autor/Plattform, Header-Shadow, Live-Vorschau.
- `ThemeGallery.tsx`: Installierte eigene Themes + Showcase-Themes (aus `src/JSON/showcase-themes.json`).
- `ThemeToggle.tsx`: Hell/Dark + Custom-Theme-Lock (wenn Custom Theme aktiv, Toggle disabled).

**State-Logik (Zustand-Beispiel):**

```ts
// src/store/settingsStore.ts
import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';

export interface Settings {
  locale: string;
  themeId: string;
  seasonalTheme: boolean;
  weatherEgg: boolean;
  reducedMotion: boolean;
}

export interface Theme {
  id: string;
  name: string;
  colors: Record<string, string>;
  headerShadow?: boolean;
  author?: { name: string; platform: string; username: string };
  sourceId?: string;
}

interface SettingsState extends Settings {
  customThemes: Theme[];
  setLocale: (l: string) => void;
  setTheme: (id: string) => void;
  toggleSeasonal: () => void;
  toggleWeather: () => void;
  toggleMotion: () => void;
  addTheme: (theme: Theme) => void;
  removeTheme: (id: string) => void;
  // …
}

export const useSettingsStore = create<SettingsState>()(
  persist(
    (set) => ({
      locale: 'de',
      themeId: 'original',
      seasonalTheme: true,
      weatherEgg: false,
      reducedMotion: false,
      customThemes: [],
      setLocale: (l) => set({ locale: l }),
      setTheme: (id) => set({ themeId: id }),
      toggleSeasonal: () => set((s) => ({ seasonalTheme: !s.seasonalTheme })),
      // …
    }),
    {
      name: 'lokro-settings',
      storage: createJSONStorage(() => localStorage),
    }
  )
);
```

---

## 5. Internationalisierung (i18n)

**Option A (empfohlen):** `i18next` + `react-i18next`.

```ts
// src/i18n.ts
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import de from '../public/locales/de.json';
import en from '../public/locales/en.json';
// …

i18n.use(initReactI18next).init({
  resources: { de: { translation: de }, en: { translation: en }, /* … */ },
  lng: 'de',
  fallbackLng: 'de',
  interpolation: { escapeValue: false },
});
```

In den JSON-Dateien liegen alle Texte der alten HTML-Seiten (Labels, Tooltips, Status-Meldungen). Die Sprachauswahl wird im `settingsStore` gespiegelt und in die URL geschrieben (`/de/settings`, `/en/settings`).

**Option B (leichtgewichtig):** Ein einfacher `useTranslation`-Hook, der ein JSON-Objekt nach Schlüssel auflöst. Für den Anfang ausreichend, später migrierbar auf i18next.

---

## 6. Routing & Sprachpräfixe

```tsx
// src/routes.tsx
import { createBrowserRouter } from 'react-router-dom';
import { AppLayout } from './components/layout/AppLayout';
import { Home } from './pages/Home';
// …

const getRoutes = (locale: string) => [
  {
    path: `:locale(${['de','en','fr','it','es','tr','la'].join('|')})`,
    element: <AppLayout />,
    children: [
      { index: element: <Home locale={locale} /> },
      { path: 'settings', element: <Settings /> },
      { path: 'join', element: <Join /> },
      { path: 'hall-of-fame', element: <HallOfFame /> },
      // …
      { path: '*', element: <NotFound /> },
    ],
  },
  { path: '/', element: <Navigate to={`/${defaultLocale}`} replace /> },
];

export const router = createBrowserRouter(getRoutes(currentLocale));
```

Wichtig: Die bestehenden Redirects (`/` → `/de/`, `bewerbung.html` → `join.html`) müssen im Router oder via `_redirects` (Netlify-Style) / GitHub Pages `404.html`-Fallback nachgebildet werden.

---

## 7. Übernahme der Spezial-Features

### 7.1 Saisonale Atmosphäre & Schnee/Eis
Statt inline-animierter `<span>`-Elemente im DOM (wie heute) kann man:

**Variante A (CSS, nahe am Original):** Eine React-Komponente `SeasonalAtmosphere`, die bei `data-season="winter"` 32 Partikel rendert. CSS-Keyframes (`snow-drift`, `ice-fall`) bleiben in einer `seasonal.css`.

**Variante B (Canvas, performanter):** Ein `<canvas>` overlay, der Schneeflocken und Eis-Splitter rendert. Bessere Kontrolle über Partikel-Anzahl und Performance, besonders auf mobilen Geräten.

Beide Varianten respektieren `reducedMotion` (keine Animation).

### 7.2 Wetter-Easter-Egg
Port von `applyWeather()` in `site.js`: `navigator.geolocation` → Open-Meteo API → `data-weather="snow"` / `"rain"` Attribut. In React als `useEffect` im `App`-Komponente oder als eigene `WeatherAtmosphere`-Komponente.

### 7.3 Custom Theme Editor
Der Editor in `settings.html` wird 1:1 zu `ThemeEditor.tsx`. Die 16 Farbvariablen (`THEME_VARS`) werden als controlled inputs (`<input type="color">`) gehalten. Live-Vorschau rendert eine Mini-Karte mit den aktuellen Variablen als inline styles.

### 7.4 Reveal-Animationen
`IntersectionObserver` wird in einen Custom Hook `useReveal(ref)` gekapselt, der eine `.in`-Klasse oder ein animiertes `opacity`/`transform` steuert.

### 7.5 Logo-Helligkeit
Logik aus `syncLogosForLuminance()` wird in einen `useEffect` gezogen, der `--bg`-Luminanz prüft und `dark-logo` vs. `light-logo` umschaltet.

---

## 8. Build & Deployment (GitHub Pages)

```json
// package.json Skripte
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "deploy": "gh-pages -d dist"
  }
}
```

`vite.config.ts`:

```ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  base: '/', // oder '/lokrogaming.github.io/' je nach Repo-Setup
  build: { outDir: 'dist' },
});
```

GitHub Pages veröffentlicht den `dist`-Ordner. Alte `.html`-URLs müssen über `public/_redirects` oder eine `404.html` mit JS-Redirect abgedeckt werden, damit bestehende Links nicht ins Leere laufen.

---

## 9. Migrationspfad (inkrementell empfohlen)

| Phase | Ziel | Dauer (geschätzt) |
|-------|------|-------------------|
| **0** | Vite + React + Tailwind aufsetzen, `main.tsx` rendert "Hallo Welt" | 0,5 Tag |
| **1** | Design System: `ui/` Komponenten (Button, Card, Chip, Switch, Modal) + Tailwind-Konfig mit alten Farben | 1–2 Tage |
| **2** | Layout: `Header`, `Footer`, `BottomNav`, `MobileNavDrawer`, `LangSwitch`, `ThemeToggle` | 1–2 Tage |
| **3** | i18n + Router: Sprach-JSONs, `routes.tsx`, erste Seite (Home) | 1 Tag |
| **4** | Store: `settingsStore` mit localStorage, Theme-Logik (Original + Custom) | 1–2 Tage |
| **5** | Seiten: Settings (Theme-Editor, Galerie), Join, HallOfFame, Changelog, Roadmap, Branding, Impressum, Datenschutz | 3–5 Tage |
| **6** | Spezial-Features: SeasonalAtmosphere (Schnee/Eis), WeatherAtmosphere, Reveal, PartnerTicker, Reveal | 2–3 Tage |
| **7** | Cleanup: Alte HTML-Dateien entfernen/archivieren, Redirects prüfen, Lighthouse-Audit | 1 Tag |

**Alternative Big-Bang:** Alle auf einmal. Nicht empfohlen, da die Seite live ist und schrittweise despleybar bleiben sollte.

---

## 10. Risiken & Offene Fragen

1. **SEO:** React Router rendert clientseitig. Für Suchmaschinen sollte Vite-Prerendering (`vite-plugin-ssr` oder statische HTML-Generierung pro Route/Sprache) geprüft werden, oder Server-Side Rendering (z. B. Remix/Next.js) in Betracht ziehen.
2. **Obfuskierte Trapdoor-Skripte:** Die beiden obfuskierten `<script>`-Blöcke in den HTML-Dateien müssen geprüft werden, ob sie funktional relevant sind, bevor sie entfernt werden.
3. **Tailwind CDN vs. Build:** Heute wird Tailwind über CDN geladen (`<script src="https://cdn.tailwindcss.com"></script>`). Im Build muss es über PostCSS eingebunden werden, um JIT-Compile und PurgeCSS zu nutzen.
4. **Performance auf mobilen Geräten:** Die Partikel-Effekte (32 Schneeflocken etc.) sollten bei `prefers-reduced-motion` oder Low-End-Geräten deaktiviert werden.
5. **GitHub Pages Base Path:** Je nachdem, ob das Repo als User-Page (`lokrogaming.github.io`) oder Project-Page läuft, muss `base` in Vite angepasst werden.

---

## 11. Nächste Schritte

1. `package.json`, `vite.config.ts`, `tailwind.config.js` anlegen.
2. `src/main.tsx` + `src/App.tsx` mit Router-Grundgerüst erstellen.
3. Erste UI-Komponente (z. B. `Button` + `Card`) als Pilot entwickeln und im alten Design vergleichen.
4. Eine einzelne Seite (z. B. `/settings`) als Pilot in React portieren, während die restlichen Seiten weiterhin als statisches HTML ausgeliefert werden (Hybrid-Betrieb während der Migration).
5. Nach erfolgreichem Pilot die restlichen Seiten migrieren.

---

*Erstellt für das LOKRO-Projekt — Ziel: Modernisierung der Codebasis bei Erhalt des bestehenden Designs und der Funktionen.*