const { siteInformation } = require('./siteConfig.json');

const url = siteInformation.url + '/cv/';

module.exports = {
  '@type': 'Person',
  '@id': url + '#ken-hawkins',
  name: siteInformation.author,
  url,
  sameAs: [
    'https://github.com/khawkins98',
    'https://toot.io/@khawkins98',
    'https://www.linkedin.com/in/allaboutken'
  ]
};
