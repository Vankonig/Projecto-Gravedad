# Smoke test de simulador (pendiente de activar en el workflow)

El conector de GitHub no puede editar `.github/workflows/` (403), así que
esto queda preparado para pegarlo por la web cuando se quiera. No está
probado todavía en este repo.

Idea, en un paso del job de macOS tras compilar: compilar también para
simulador (`-sdk iphonesimulator -destination 'generic/platform=iOS Simulator'`),
arrancar un iPhone con `xcrun simctl boot`, `simctl install`, `simctl launch`
con el bundle `com.vankonig.proyectogravedad`, esperar ~10 s, verificar que
el proceso sigue vivo (`simctl spawn booted launchctl list`) y guardar
`simctl io booted screenshot` + el log en `ci-output/`. Si la app muere al
arrancar (el patrón SKView 0x0), el run debe fallar antes de dar el IPA por bueno.
El sensor de movimiento no existe en simulador: eso solo se prueba en el
iPhone físico; los botones ↺ ↻ cubren el giro manual.
