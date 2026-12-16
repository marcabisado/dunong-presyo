/* Dunong Presyo settings. Change these after the Cloudflare setup (see worker/README.md). */
window.PRESYO = {
  api: 'https://presyo-api.dunong.org',   /* the Worker's custom domain; '' turns off station reports */
  site: 'https://presyo.dunong.org',
  turnstile: '',                          /* Cloudflare Turnstile site key; leave '' until you make one */
  reportCities: ['paranaque'],            /* cities with a station list and reports */
  email: 'dunong.org@gmail.com'
};
