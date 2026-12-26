# Aggiornamento mensile
1. Crea un repository GitHub pubblico e carica tutti i file, inclusa la cartella .github.
2. In Actions abilita i workflow e avvia manualmente "Aggiorna prezzi diamanti" per il primo test. Il repository deve consentire al workflow di scrivere i contenuti.
3. Il job è pianificato il primo giorno del mese alle 06:17 UTC. OpenFacet fornisce una stima per il naturale 1 ct G VS1 rotondo. Se la fonte non risponde, il job fallisce e conserva il file precedente.
4. Sostituisci UTENTE e REPOSITORY in blogger-patch.html e incolla il contenuto dopo lo script della pagina Blogger. Se il ramo si chiama diversamente da main, modifica anche quello.
5. Il valore lab-grown resta manuale. Aggiorna lab_usd e lab_reference in prices.json con una fonte comparabile. Il workflow li conserva.
6. Il comparatore usa coefficienti illustrativi per le altre caratteristiche. Il cambio resta manuale. Verifica le condizioni d'uso della fonte prima della pubblicazione.
