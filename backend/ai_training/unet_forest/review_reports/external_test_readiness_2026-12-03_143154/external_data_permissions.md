# External data and permission requirements

No external imagery, masks, labels, pretrained weights, or packages were downloaded or installed for this review. No account credentials or secrets were read.

## Required data

For either candidate window, a future independent 2021 test set requires:

1. Sentinel-2 L2A B04/B03/B02/B08 scenes covering the selected geography and 2021 time interval.
2. Same-observation SCL (preferred) or another validated cloud/cirrus/shadow-quality source. If using s2cloudless or Cloud Score+, retain exact scene linkage and QA version.
3. ESA WorldCover 2021 v200 map covering the same geography.
4. Scene/product metadata and geospatial footprint information for alignment and provenance.
5. For remediation of existing training cloud quality: original 2021 composite scene manifest and matching QA plus compositing rules, or an official quality mask aligned to the exact existing composite. Public scene-level QA alone does not satisfy this requirement.

## Official access and terms

- **Copernicus Data Space Ecosystem:** OData documentation supports catalog discovery. Its official token documentation says an access token is required to download products. A CDSE account and authorized token workflow are therefore required for direct product downloads. The user must authorize any credentialed access; credentials must not be put in code, reports, or logs.
- **Google Earth Engine:** the Earth Engine catalog provides Sentinel-2 harmonized SR, cloud probability, Cloud Score+, and WorldCover collections. Access requires Earth Engine registration and an authorized Cloud project; check current account/project requirements, quotas, and export limits before use. No account was used in this review.
- **WorldCover:** respect the catalog/product license and attribution requirements (the catalog identifies CC BY 4.0).

## Approval gate

Before acquisition, the user must approve the chosen provider, candidate area, product/date filters, required downloads/exports, and any account/project use. If authentication is unavailable or access prompts for approval, stop; do not use stored credentials or attempt an alternate access path. Acquisition and data preparation remain unstarted.

Official references:

- [CDSE OData API](https://documentation.dataspace.copernicus.eu/APIs/OData.html)
- [CDSE access-token documentation](https://documentation.dataspace.copernicus.eu/APIs/Token.html)
- [Earth Engine registration/access](https://console.cloud.google.com/earth-engine)
- [Earth Engine WorldCover v200 catalog](https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200)
