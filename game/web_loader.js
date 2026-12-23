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
		if (isPck) { // too big for one file: two halves, joined back together
			return Promise.all([txtUrl, txtUrl.replace('index.pck.txt', 'index.pck2.txt')].map(function (u) {
				return realFetch(u, init).then(function (res) {
					if (!res.ok) throw new Error('Could not download the game data (' + res.status + ')');
					return res.text();
				}).then(b64ToBytes);
			})).then(function (parts) {
				const size = parts[0].length + parts[1].length;
				return new Response(new Blob(parts), { status: 200, headers: { 'Content-Type': 'application/octet-stream', 'Content-Length': String(size) } });
			});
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
