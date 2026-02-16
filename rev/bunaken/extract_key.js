// 1. The "String Repository"
// This array was extracted directly from the binary.
function w() {
    let n = [
        "WR0tF8oezmkl", "toString", "W603xSol", "1tlHJnY", "1209923ghGtmw", 
        "text", "13820KCwBPf", "byteOffset", "40xRjnfn", "Cfa9", 
        "bNaXh8oEW6OiW5FcIq", "alues", "lXNdTmoAgqS0pG", "D18RtemLWQhcLConW5a", 
        "nCknW4vfbtX+", "WOZcIKj+WONdMq", "FCk1cCk2W7FcM8kdW4y", "a8oNWOjkW551fSk2sZVcNa", 
        "yqlcTSo9xXNcIY9vW7dcS8ky", "from", "iSoTxCoMW6/dMSkXW7PSW4xdHaC", 
        "c0ZcS2NdK37cM8o+mW", "377886jVoqYx", "417805ESwrVS", "7197AxJyfv", 
        "cu7cTX/cMGtdJSowmSk4W5NdVCkl", "W7uTCqXDf0ddI8kEFW", "write", "encrypt", 
        "ted", "xHxdQ0m", "byteLength", "6CCilXQ", "304OpHfOi", "set", 
        "263564pSWjjv", "subtle", "945765JHdYMe", "SHA-256", "Bu7dQfxcU3K", "getRandomV"
    ];
    return w = function() { return n }, w();
}

// 2. The Deobfuscator Function ('c' or 's' in the original code)
// This function takes an index and a decryption key to reveal the string.
function c(n, r) {
    n = n - 367; // The offset used in the original code
    let t = w();
    let x = t[n];

    if (c.uRqEit === void 0) {
        var b = function(i) {
            let f = "", a = "";
            for (let d = 0, o, e, p = 0; e = i.charAt(p++); ~e && (o = d % 4 ? o * 64 + e : e, d++ % 4) ? f += String.fromCharCode(255 & o >> (-2 * d & 6)) : 0) 
                e = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/=".indexOf(e);
            for (let d = 0, o = f.length; d < o; d++) 
                a += "%" + ("00" + f.charCodeAt(d).toString(16)).slice(-2);
            try { return decodeURIComponent(a); } catch (e) { return a; }
        };

        let U = function(i, B) {
            let f = [], a = 0, d, o = "";
            i = b(i);
            let e;
            for (e = 0; e < 256; e++) f[e] = e;
            for (e = 0; e < 256; e++) a = (a + f[e] + B.charCodeAt(e % B.length)) % 256, d = f[e], f[e] = f[a], f[a] = d;
            e = 0, a = 0;
            for (let p = 0; p < i.length; p++) 
                e = (e + 1) % 256, a = (a + f[e]) % 256, d = f[e], f[e] = f[a], f[a] = d, o += String.fromCharCode(i.charCodeAt(p) ^ f[(f[e] + f[a]) % 256]);
            return o;
        };
        c.yUvSwA = U, c.MmZTqk = {}, c.uRqEit = !0;
    }

    let u = t[0], I = n + u, A = c.MmZTqk[I];
    
    // Memoization check
    if (!A) {
        if (c.ftPoNg === void 0) c.ftPoNg = !0;
        x = c.yUvSwA(x, r); // The actual decryption call
        c.MmZTqk[I] = x;
    } else {
        x = A;
    }
    return x;
}

// 3. Execution
// In the binary source, we found this line: 
// z = await m(Buffer[y(380)](s(373,"rG]G")), v);
// This 's(373, "rG]G")' is what we want to see.

console.log("--- Deobfuscation Result ---");
console.log("Input Index: 373");
console.log("Input Key:   'rG]G'");
console.log("Decrypted:   " + c(373, "rG]G"));
