/* Dunong Presyo settings. Change these after the Cloudflare setup (see worker/README.md). */
window.PRESYO = {
  api: 'https://presyo-api.dunong.org',   /* the Worker's custom domain; '' turns off station reports */
  site: 'https://presyo.dunong.org',
  turnstile: '0x4AAAAAAG0CVdmjqQwbVyDT', /* Cloudflare Turnstile site key (public); the secret is on the report server */
  reportCities: ['paranaque'],            /* cities with a station list and reports */
  esriKey: '',                            /* ArcGIS Location Platform API key for the map's Satellite view; '' hides the Satellite button */
  email: 'dunong.org@gmail.com'
};
