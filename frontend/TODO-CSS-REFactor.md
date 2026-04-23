sure# CSS Organization Plan

**Current state:**
- App.css: Global theme vars + layout + home + components (overloaded)
- src/main.css: Similar global + layout styles (duplicate?)
- src/index.css: Tailwind directives + vite template styles
- styles/home.css: Home page specific
- styles/admin.css, auth.css, profile.css etc.: Page-specific

**Plan to separate:**
1. **src/styles/theme.css**: All :root vars (light/dark), global * { box-sizing }
2. **src/styles/layout.css**: Layout, sidebar, navbar, mobile header classes
3. **src/styles/components.css**: Cards, buttons, inputs, tables (reusable)
4. **src/styles/home.css**: .stats-grid, .stat-card, .content-grid (expand)
5. **src/App.css**: Empty or Tailwind-only utilities (minimal)
6. Update imports:
   - App.jsx: import './styles/theme.css'; import './styles/layout.css'; 
   - Home.jsx: import '../styles/home.css'; 
   - Auth pages: import '../styles/auth.css';
7. Ensure Tailwind content paths include styles/*.css

**Benefits:**
- Modular: Each page imports only needed CSS
- Tailwind + Custom CSS coexist
- ThemeContext vars available everywhere
- Smaller bundle sizes

Proceed?
