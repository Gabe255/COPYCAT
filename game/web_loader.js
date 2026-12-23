// Hosting only serves common file types, so the engine and game data ship as
// base64 text (the engine also gzip-compressed). Turn them back into bytes here.
(function () {
	const realFetch = window.fetch.bind(window);
	function b64ToBytes(txt) {
		const bin = atob(txt.trim());
		const out = new Uint8Array(bin.length);
		for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
		return out;
	}
	window.fetch = function (input, init) {
		const url = typeof input === 'string' ? input : (input && input.url) || '';
		const isWasm = /index\.wasm(\?|$)/.test(url);
		const isPck = /index\.pck(\?|$)/.test(url);
		if (!isWasm && !isPck) return realFetch(input, init);
		const txtUrl = url.replace(/index\.(wasm|pck)/, 'index.$1.txt');
		if (isPck) { // too big for one file: pieces, turned back into bytes one at a time so a tablet never holds it all twice
			return (async function () {
				const blobs = [];
				for (let i = 0; i < PARTS; i++) {
					const res = await realFetch(url.replace(/index\.pck/, 'index.pck.' + i + '.txt'), init);
					if (!res.ok) throw new Error('Could not download the game data (' + res.status + ')');
					blobs.push(new Blob([b64ToBytes(await res.text())]));
				}
				const all = new Blob(blobs);
				return new Response(all, { status: 200, headers: { 'Content-Type': 'application/octet-stream', 'Content-Length': String(all.size) } });
			})();
		}
		return realFetch(txtUrl, init).then(function (res) {
			if (!res.ok) return res;
			return res.text().then(function (txt) {
				const bytes = b64ToBytes(txt);
				const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
				return new Response(stream, { status: 200, headers: { 'Content-Type': 'application/wasm' } });
			});
		});
	};
})();
