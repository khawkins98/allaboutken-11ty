module.exports = {
  pagination: {
    data: 'collections.all',
    size: 1,
    alias: 'cardPage',
    before: (items) =>
      items.filter(
        (p) =>
          p &&
          p.data &&
          p.data.layout &&
          p.url &&
          typeof p.url === 'string' &&
          !/\.(xml|txt|xsl|json)$/.test(p.url)
      ),
  },
  eleventyComputed: {
    permalink: (data) => (data.cardPage && data.cardPage.url ? `social${data.cardPage.url}` : false),
  },
};
