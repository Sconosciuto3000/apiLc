const ordine = document.getElementById("content-order");
const token = document.getElementById("content-token");

const output_p = document.getElementById("content-output");
const download_b = document.getElementById("content-download");

function new_order() {
    const parametri = new URLSearchParams(window.location.search);
    const token_para = parametri.get("token");
    const order = parametri.get("order");
    const new_token = parametri.get("new");

    if (token_para) {
        //console.log("Token trovato");
        document.getElementById("content-token").value = token_para;
    } else {
        //console.log("Token non trovato");
    }

    if (order) {
        //console.log("Token trovato");
        document.getElementById("content-order").value = order;
    } else {
        //console.log("Token non trovato");
    }

    
    
    if (new_token) {
        document.cookie = `order=${order}; max-age=31536000; path=/download/`;
        document.cookie = `token=${token_para}; max-age=31536000; path=/download/`;
        output_p.textContent = "Your order and token have been saved on this device. They will be automatically re-entered when you reopen the page. You can close the page";
        output_p.style.color = "white";
        return;
    }
    
    const order_nr = document.cookie.split("; ").find(r => r.startsWith("order="))?.split("=")[1];
    const token_str = document.cookie.split("; ").find(r => r.startsWith("token="))?.split("=")[1];
    
    if (order_nr != undefined && token_str != undefined) {
        ordine.value = order_nr;
        token.value = token_str;
        return;
    }
}

async function unlock_file() {
    const risposta = await fetch("https://api.apilc.ch/download", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            order: String(ordine.value),
            token: String(token.value)
        })
    });

    const dati = await risposta.json()
    if (dati.status == "ok") {
        output_p.textContent = "File pronto";
        output_p.style.color = "green";
        download_b.onclick = function() {window.location.replace(`https://api.apilc.ch/download/${token.value}`)}
        download_b.style.display = "block";
        document.cookie = `order=${ordine.value}; max-age=604800; path=/download/`;
        document.cookie = `token=${token.value}; max-age=604800; path=/download/`;
    } else if (dati.status == "wait") {
        if (dati.start_date == "Null") {
            output_p.innerHTML = "In line";
            output_p.style.color = "white";
            return;
        }
        const inizio = new Date(dati.start_date);
        const fine_prevista = new Date(inizio.getTime() + dati.estimated_seconds * 1000)
        const diffMs = fine_prevista - new Date();
        if (diffMs <= 0) {
            output_p.innerHTML = "Almost ready";
            output_p.style.color = "white";
            return;
        }
        const ore = Math.floor(diffMs / (1000 * 60 * 60));
        const minuti = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));
        const testoOre = ore === 1 ? "1 hour" : `${ore} hours`;
        const testoMinuti = minuti === 1 ? "1 minute" : `${minuti} minutes`;
        output_p.innerHTML = `Estimated completion date: <br>${testoOre} e ${testoMinuti}`;
        output_p.style.color = "white";
    } else {
        output_p.textContent = `Error: ${dati.detail}`;
        output_p.style.color = "red";
    }
}

new_order()

// {"status": "wait", "estimated_seconds": ordine["estimated_seconds"], "start_date": ordine["start_date"]}