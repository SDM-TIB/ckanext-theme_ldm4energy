[![CKAN](https://img.shields.io/badge/ckan-2.9-orange.svg?style=flat-square)](https://github.com/ckan/ckan/tree/2.9)

# ckanext-theme_ldm_tib

This CKAN extension provides the theme of the main instance of the [Leibniz Data Manager](https://service.tib.eu/ldmservice/) (LDM) as hosted by the [Technische Informationsbibliothek](https://www.tib.eu/) (TIB).

## Requirements

This extension has been tested with CKAN 2.9.

## Installation

As usual for CKAN extensions, you can install `ckanext-theme_ldm_tib` as follows:

```bash
git clone git@github.com:SDM-TIB/ckanext-theme_ldm_tib.git
pip install -e ./ckanext-theme_ldm_tib
```

After installing the plugin, add `TIBtheme` to the plugins in your `ckan.ini`.

## Configuration

The following option can be set in the `[app:main]` section of your `ckan.ini`:

| Option | Default | Description |
|---|---|---|
| `tibtheme.support_email` | *not set* | Support contact shown in the footer, the imprint and the info pages. If the option is not set (or not a valid e-mail address), no support contact is shown. |

The support address is not embedded as plain text in the HTML.
The link carries an encrypted target that is decoded by JavaScript when the link is used, and the visible text is assembled with CSS.
This is an obfuscation against simple address harvesters and not a security measure.
Without JavaScript the address is still readable but the link does not open the mail client.

## Changelog

If you are interested in what has changed, check out the [changelog](CHANGELOG.md).

## License

`ckanext-theme_ldm_tib` is licensed under AGPL-3.0, see the [license file](LICENSE).