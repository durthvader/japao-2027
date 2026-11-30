/* The shared financial portal is served on its authenticated origin. */
window.JP27_CONFIG = Object.freeze({
  provider: 'cloudflare-redirect',
  portalUrl: 'https://japao-2027-financeiro.alloha-ops.workers.dev/financeiro/'
});
if (window.location.origin !== new URL(window.JP27_CONFIG.portalUrl).origin) {
  window.location.replace(window.JP27_CONFIG.portalUrl + window.location.search + window.location.hash);
}
