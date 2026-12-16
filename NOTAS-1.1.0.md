# Borikén 1.1.0 build 41 — versión final

- Sonidos de gemas por otra ruta: match 12 "corazón" y swap 1 "desliza" se sintetizan en memoria y suenan por AVAudioEngine a volumen completo, sin depender de cargar el wav. El wav queda solo como fallback.
- Si un ajuste viejo dejó Efectos apagado, la 1.1.0 lo enciende una sola vez al abrir; después manda la elección de William en Ajustes/pausa.
- Sesión `.playback` sin mezcla, reactivada antes de cada efecto.
- Título MULTIJUGADOR en una sola línea centrada (20 pt, sin partir la R); aplica a todo título largo de esas pantallas, ES y EN.
