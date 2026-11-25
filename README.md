# auguri-calendario

Archivio pubblico delle proposte di auguri di **CALENDARIO 3D**, per il calendario PERSONALE.

- Qui arrivano, una volta a settimana, proposte **nuove** di auguri: compleanno, onomastico, anniversario (poi anche laurea e diploma).
- Sono testi originali e **mai uguali** a quelli che l'app ha già. Niente gif, frasi fatte o filastrocche.
- **Non ci sono nomi veri**: al posto del nome c'è `{nome}`, che l'app sostituisce sul telefono.
- L'archivio è pubblico perché l'app lo legge senza password. Dentro non c'è niente di personale.

## Come è fatto

Un solo file, `auguri.json`:

```json
{
  "formato": 1,
  "aggiornato": "AAAA-MM-GG",
  "auguri": [
    { "ev": "B", "gruppo": "figli", "tags": "", "testo": "Buon compleanno {nome}! …" }
  ]
}
```

- `ev`: `B` = compleanno, `O` = onomastico, `A` = anniversario.
- `gruppo`: per chi è l'augurio, con gli stessi nomi dell'app (`figli`, `fratello`, `amico`, `coppiaFigli`, `coppiaFratelli`, `coppiaAmici`, …).
- `tags`: facoltativi (per esempio `anni`, oppure `giorno:MM-GG` per i santi).
- `testo`: con `{nome}`, `{anni}` e `{a|b}` per il maschile e il femminile.

## Chi scrive e chi legge

- **Scrive**: Claude, una volta a settimana, solo testi nuovi già controllati (mai uguali a quelli dell'app, nessun nome vero).
- **Legge**: CALENDARIO 3D, una volta a settimana; prende solo i testi che non ha già.

**Stato (25/11/2026)**: archivio pronto e ancora vuoto. Il collegamento dell'app e il compito settimanale di Claude arrivano con una prossima versione.
