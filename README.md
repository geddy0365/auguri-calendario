# auguri-calendario

Archivio pubblico delle proposte di auguri di **CALENDARIO 3D** (e del CALENDARIO della suite **I.A. Suitable**), per il calendario PERSONALE.

- Qui arrivano, una volta a settimana, proposte **nuove** di auguri: compleanno, onomastico, anniversario.
- Sono per **amici e parenti** (fratelli e sorelle, nipoti, cognati, zii, cugini, generi, suoceri). Ce ne sono anche alcuni per moglie, figli, mamma e papà: l'app li usa solo se si accende l'interruttore apposta.
- Sono testi originali e **mai uguali** a quelli che l'app ha già. Niente gif, frasi fatte o filastrocche. Le citazioni vengono solo da opere libere (autori antichi o classici), fatte proprie.
- **Non ci sono nomi veri**: al posto del nome c'è `{nome}`, che l'app sostituisce sul telefono.
- L'archivio è pubblico perché l'app lo legge senza password. Dentro non c'è niente di personale.

## Come è fatto

Un solo file, `auguri.json`:

```json
{
  "formato": 1,
  "aggiornato": "AAAA-MM-GG",
  "auguri": [
    { "ev": "B", "gruppo": "amico", "tags": "", "testo": "Buon compleanno {nome}! …", "data": "AAAA-MM-GG" }
  ]
}
```

- `ev`: `B` = compleanno, `O` = onomastico, `A` = anniversario.
- `gruppo`: per chi è l'augurio, con gli stessi nomi dell'app (`amico`, `fratello`, `famiglia`, `nipote`, `zio`, `cugino`, `cognato`, `suocero`, `genero`, `parenti`, `coppia`, `coppiaFratelli`, `coppiaAmici`, …; per la famiglia stretta `moglie`, `figli`, `mamma`, `papa`, `nostro`).
- `tags`: facoltativi (`anni`, `santo`, `con`, `nozze`, oppure `giorno:MM-GG` per i santi).
- `testo`: da 20 a 600 caratteri, con `{nome}` (obbligatorio, tranne che per moglie, mamma, papà, figli e «nostro»), `{anni}`, `{santo}`, `{con}`, `{nozze}` (solo col tag giusto) e `{a|b}` per il maschile e il femminile. Niente link, indirizzi o simboli `< > @ \`.
- `data`: il giorno in cui il testo è arrivato. Nelle due settimane dopo, l'app lo segna come 🆕 NUOVO DELLA SETTIMANA.

## Controllo

- `controlla.py` controlla l'archivio con le stesse regole dell'app (`python3 controlla.py`; con `--ripara --oggi AAAA-MM-GG` toglie gli scartati e i doppioni e riscrive il file).
- `gia_in_app.txt` contiene solo le impronte (SHA-256) dei messaggi che l'app ha già, per non ripeterli: i testi dell'app qui non ci sono.

## Chi scrive e chi legge

- **Scrive**: Claude, una volta a settimana (il lunedì, prima dell'alba), solo testi nuovi già controllati: mai uguali a quelli dell'app né a quelli già qui, nessun nome vero, al massimo 3000 testi in tutto.
- **Legge**: CALENDARIO 3D, da sola una volta a settimana (e quando si tocca 🔄 CONTROLLA ADESSO). Tiene i testi già arrivati anche se qui venissero tolti; l'augurio dell'anno scelto per ogni persona non cambia mai da solo.

**Stato (13/12/2026)**: primi 71 auguri. L'app li legge dalla versione 3.4.64.
