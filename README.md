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

All options are optional and can be set in the `[app:main]` section of your `ckan.ini`.
Boolean options accept the values understood by CKAN (`true`/`false`, `yes`/`no`, `on`/`off`, `1`/`0`).

### Extension options

| Option | Type | Default | Description                                                                                                                                                                                                                                                                                                                                                                                                                                  |
|---|---|---|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `tibtheme.is_TIBservice_instance` | bool | `false` | Marks the instance as the TIB service instance of the LDM. If enabled, the *Register* link in the header points to the LDM registration page (`/LDM-register`) instead of the default CKAN registration form, the *About* page shows the TIB-specific text (including the TIB logos), and the TIB banner image is shown on the *About* and *API* pages (unless the styled header is enabled). If disabled, the generic *About* text is used. |
| `tibtheme.default_instance_name` | string | *empty* | Name of the organization or project the instance is installed for. If set, the generic *About* text contains the sentence "This is an instance of the tool installed for: *name*." Only used if `tibtheme.is_TIBservice_instance` is disabled.                                                                                                                                                                                               |
| `tibtheme.styled_header_enabled` | bool | `false` | Shows the LDM banner image below the login bar in the header and styles the header with a shadow. If enabled, the banner is no longer repeated on the *About* and *API* pages.                                                                                                                                                                                                                                                               |
| `tibtheme.styled_footer_enabled` | bool | `false` | Uses the styled footer containing the TIB and Leibniz Association logos, the legal notices, and the support contact. If enabled, the logo block is no longer repeated at the bottom of the *About* and *API* pages.                                                                                                                                                                                                                          |
| `tibtheme.show_object_icon_in_package_item` | bool | `true` | Shows the icon of the dataset type (dataset, imported dataset, GitHub, service) in the dataset lists.                                                                                                                                                                                                                                                                                                                                        |
| `tibtheme.support_email` | string | *not set* | Support contact shown in the footer, the imprint, and the info pages (*About*, *API*, *Demo*, *LDM register*). If the option is not set (or not a valid e-mail address), no support contact is shown. An invalid value is logged once as a warning. See [below](#obfuscation-of-the-support-address) for details.                                                                                                                            |
| `tibtheme.legal_notices_enabled` | bool | `false` | Master switch for the legal notices. Enables the *Legal Notices* list in the footer, the cookies alert (see `tibtheme.show_cookies_alert`), and the two mandatory consent checkboxes (*Special Conditions* and *Data Protection*) on the user registration form. When enabled, `user_create` rejects registrations of non-sysadmin users that did not accept both. Sysadmins and internal calls (`ignore_auth`) are exempt.                  |
| `tibtheme.show_cookies_alert` | bool | `true` | Shows the cookies alert. Only effective if `tibtheme.legal_notices_enabled` is enabled.                                                                                                                                                                                                                                                                                                                                                      |
| `tibtheme.legal_notices_TIB_terms_use_enabled` | bool | `false` | Adds the link to the TIB Terms of Use to the legal notices (English or German version depending on the language of the user). Only effective if `tibtheme.legal_notices_enabled` is enabled.                                                                                                                                                                                                                                                 |
| `tibtheme.special_conditions_LDM_enabled` | bool | `false` | Adds the link to the *Special Conditions TIB LDM* page (`/special_conditions_LDM`) to the legal notices. Only effective if `tibtheme.legal_notices_enabled` is enabled.                                                                                                                                                                                                                                                                      |
| `tibtheme.data_privacy_enabled` | bool | `false` | Adds the link to the *Data Privacy Statement* page (`/data_privacy`) to the legal notices. Only effective if `tibtheme.legal_notices_enabled` is enabled.                                                                                                                                                                                                                                                                                    |
| `tibtheme.imprint_enabled` | bool | `false` | Adds the link to the *Imprint* page (`/imprint`) to the legal notices. Only effective if `tibtheme.legal_notices_enabled` is enabled.                                                                                                                                                                                                                                                                                                        |
| `tibtheme.accessibility_statement_enabled` | bool | `false` | Adds the link to the *Accessibility Statement* page (`/accessibility_statement`) to the legal notices. Only effective if `tibtheme.legal_notices_enabled` is enabled.                                                                                                                                                                                                                                                                        |

Note that the pages themselves (`/imprint`, `/data_privacy`, `/special_conditions_LDM`, `/accessibility_statement`) are always available.
The options above only control whether they are linked in the footer.

### CKAN options used by the extension

| Option | Default | Description |
|---|---|---|
| `ckan.site_logo` | *not set* | Logo shown in the header. If the option is empty or still points to the CKAN default logo, the TIB logo (`/images/TIB_logo.png`) is used. Values starting with `http` are used as is, everything else is treated as a local path or upload. |
| `ckan.site_title` | *CKAN default* | Used as the `alt` text of the logo and in the footer link to the *About* page. |
| `ckan.plugins` | | If the `matomo` plugin is loaded, the data privacy page includes the section about the web analysis tool Matomo (including the opt-out). |

### Options of ckanext-tibimport

The following options belong to the companion extension `tibimport`.
They are only evaluated if the `tibimport` plugin is loaded; otherwise a single warning is logged and the features are disabled.

| Option | Type | Default | Description |
|---|---|---|---|
| `tibimport.show_vdatasets_virtual_ribbon` | bool | `false` | Shows the *Imported* ribbon on imported datasets (type `vdataset`) in the dataset lists. |
| `tibimport.show_vdatasets_virtual_source_ribbon` | bool | `false` | Shows a ribbon with the name of the source repository on imported datasets in the dataset lists. |
| `tibimport.updatedatasets_enabled` | bool | | Enables the automatic update of imported datasets. This extension only provides the setting in the admin configuration page; it is evaluated by `tibimport`. |

### Configuration via the admin interface

The following options can also be changed at runtime by a sysadmin on the CKAN configuration page (`/ckan-admin/config`).
Values stored there are kept in the database and take precedence over the values in `ckan.ini`.

* `tibtheme.legal_notices_enabled`
* `tibtheme.show_cookies_alert`
* `tibtheme.legal_notices_TIB_terms_use_enabled`
* `tibtheme.special_conditions_LDM_enabled`
* `tibtheme.data_privacy_enabled`
* `tibtheme.imprint_enabled`
* `tibtheme.accessibility_statement_enabled`
* `tibimport.updatedatasets_enabled` (only shown if the `tibimport` plugin is loaded)

In addition, the site title and the site logo can be edited there.
The remaining options, including `tibtheme.support_email`, are only read from `ckan.ini`.

### Example

```ini
[app:main]
ckan.plugins = ... TIBtheme ...

# Instance
tibtheme.is_TIBservice_instance = false
tibtheme.default_instance_name = My Research Institute / Project
tibtheme.styled_header_enabled = false
tibtheme.styled_footer_enabled = false
tibtheme.show_object_icon_in_package_item = true
tibtheme.support_email = support@example.org

# Legal notices
tibtheme.legal_notices_enabled = true
tibtheme.show_cookies_alert = true
tibtheme.legal_notices_TIB_terms_use_enabled = false
tibtheme.special_conditions_LDM_enabled = true
tibtheme.data_privacy_enabled = true
tibtheme.imprint_enabled = true
tibtheme.accessibility_statement_enabled = true

# Only with ckanext-tibimport
tibimport.show_vdatasets_virtual_ribbon = true
tibimport.show_vdatasets_virtual_source_ribbon = false
```

### Obfuscation of the support address

The support address is not embedded as plain text in the HTML.
The link carries an encrypted target that is decoded by JavaScript when the link is used, and the visible text is assembled with CSS.
This is an obfuscation against simple address harvesters and not a security measure.
Without JavaScript the address is still readable but the link does not open the mail client.

## Changelog

If you are interested in what has changed, check out the [changelog](CHANGELOG.md).

## License

`ckanext-theme_ldm_tib` is licensed under AGPL-3.0, see the [license file](LICENSE).