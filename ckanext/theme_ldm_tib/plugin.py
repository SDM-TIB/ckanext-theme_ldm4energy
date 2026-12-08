import logging
import re

import ckan.lib.helpers as h
import ckan.plugins as plugins
import ckan.plugins.toolkit as toolkit
from ckan.common import config, request
from ckan.lib.plugins import DefaultTranslation
from ckanext.theme_ldm_tib import actions
from flask import Blueprint
from markupsafe import escape

log = logging.getLogger(__name__)

_warned = set()

# HELPERS
legal_config = {
    'en': {'terms_of_use_link': 'https://www.tib.eu/en/service/terms-of-use/'},
    'de': {'terms_of_use_link': 'https://www.tib.eu/de/service/benutzungsordnung'}
}


def N_(message):
    """Mark a string for extraction without translating it (translated at call time)."""
    return message


DATASET_TYPE_TITLES = {
    'dataset': N_('Dataset'),
    'vdataset': N_('Imported Dataset'),
    'github': N_('GitHub'),
    'service': N_('Service'),
}


# Obfuscation of e-mail addresses against harvesting by simple crawlers.
# Characters of the three ranges (0-9 and ".,-+/:", "@A-Z", "a-z") are shifted by the
# vector; support_mail.js shifts them back when the link is used.
MAILTO_VECTOR = -4
MAILTO_RANGES = ((0x2B, 0x3A), (0x40, 0x5A), (0x61, 0x7A))

# Plausibility check for the configured support address
SUPPORT_EMAIL_PATTERN = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

CKAN_DEFAULT_LOGOS = ('', '/base/images/ckan-logo.png')
TIB_DEFAULT_LOGO = '/images/nfdi4energy_logo_cut.png'


def support_email():
    """E-mail address of the support channel (``tibtheme.support_email``).

    There is no default. Returns ``None`` if the option is not set (or does not
    look like an e-mail address); the templates then do not show any support
    contact.
    """
    value = (config.get('tibtheme.support_email') or '').strip()
    if not value:
        return None
    if not SUPPORT_EMAIL_PATTERN.match(value):
        if 'support_email' not in _warned:
            _warned.add('support_email')
            log.warning('tibtheme.support_email is not a valid e-mail address; the support contact is not shown.')
        return None
    return value


def obfuscate_mailto(address, vector=MAILTO_VECTOR):
    """Encrypt ``mailto:<address>`` so that the address is not part of the markup.

    This is an obfuscation against simple harvesters and not a security measure.
    """
    result = []
    for char in 'mailto:' + address:
        code = ord(char)
        for start, end in MAILTO_RANGES:
            if start <= code <= end:
                code = start + (code - start + vector) % (end - start + 1)
                break
        result.append(chr(code))
    return ''.join(result)


def obfuscated_mailto_link(address, aria_label=None, css_class=None):
    """Link to an e-mail address that does not contain the address as plain text.

    The target is stored encrypted in ``data-mailto-token``. The visible text is
    split up; "@" and "." are added by CSS (``ldm-mail-at`` and ``ldm-mail-dot``).
    """
    text = ''.join(
        '<span class="ldm-mail-at"></span>' if part == '@' else
        '<span class="ldm-mail-dot"></span>' if part == '.' else
        str(escape(part))
        for part in re.split(r'([@.])', address) if part
    )
    attributes = 'href="#" data-mailto-token="{}" data-mailto-vector="{}"'.format(
        escape(obfuscate_mailto(address)), MAILTO_VECTOR)
    if css_class:
        attributes += ' class="{}"'.format(escape(css_class))
    if aria_label:
        attributes += ' aria-label="{}"'.format(escape(aria_label))
    return h.literal('<a {}>{}</a>'.format(attributes, text))


def support_email_link():
    """Obfuscated link to the support address; empty if no address is configured."""
    address = support_email()
    if not address:
        return ''
    return obfuscated_mailto_link(address, aria_label=toolkit._('Send an email to the support team'))


def tibimport_available():
    """True if the tibimport plugin is loaded; logs a single warning otherwise."""
    if plugins.plugin_loaded('tibimport'):
        return True
    if 'tibimport' not in _warned:
        _warned.add('tibimport')
        log.warning('tibimport plugin is not loaded: imported-dataset ribbons '
                    'and the auto-update admin option are disabled.')
    return False


def show_vdatasets_virtual_ribbon():
    return tibimport_available() and toolkit.asbool(
        config.get('tibimport.show_vdatasets_virtual_ribbon', False))


def show_vdatasets_virtual_source_ribbon():
    return tibimport_available() and toolkit.asbool(
        config.get('tibimport.show_vdatasets_virtual_source_ribbon', False))


def get_legal_notice_link(lang='en', term=''):
    if lang != 'de':
        lang = 'en'
    return legal_config[lang][term]


def show_cookies_alert():
    value = config.get('tibtheme.show_cookies_alert', True)
    return toolkit.asbool(value)


def styled_header_enabled():
    value = config.get('tibtheme.styled_header_enabled', False)
    return toolkit.asbool(value)


def styled_footer_enabled():
    value = config.get('tibtheme.styled_footer_enabled', False)
    return toolkit.asbool(value)


def get_site_logo_filename():
    logo = (config.get('ckan.site_logo') or '').strip()
    if logo in CKAN_DEFAULT_LOGOS:
        return h.url_for_static_or_external(TIB_DEFAULT_LOGO)
    if logo.startswith('http'):
        return logo
    return h.url_for_static_or_external(logo)


def legal_notices_enabled():
    value = config.get('tibtheme.legal_notices_enabled', False)
    return toolkit.asbool(value)


def legal_notices_TIB_terms_use_enabled():
    value = config.get('tibtheme.legal_notices_TIB_terms_use_enabled', False)
    return toolkit.asbool(value)


def special_conditions_LDM_enabled():
    value = config.get('tibtheme.special_conditions_LDM_enabled', False)
    return toolkit.asbool(value)


def data_privacy_enabled():
    value = config.get('tibtheme.data_privacy_enabled', False)
    return toolkit.asbool(value)


def imprint_enabled():
    value = config.get('tibtheme.imprint_enabled', False)
    return toolkit.asbool(value)


def accessibility_statement_enabled():
    value = config.get('tibtheme.accessibility_statement_enabled', False)
    return toolkit.asbool(value)


def is_matomo_plugin_enabled():
    return 'matomo' in toolkit.aslist(config.get('ckan.plugins', ''))


def is_TIBservice_instance():
    return toolkit.asbool(config.get('tibtheme.is_TIBservice_instance', False))


def default_instance_name():
    return config.get('tibtheme.default_instance_name', "")


def get_dataset_authors_string(dataset_dict):
    authors = []
    if dataset_dict.get('author'):
        authors.append(dataset_dict['author'])
    for extra in dataset_dict.get('extra_authors') or []:
        name = extra.get('extra_author') if isinstance(extra, dict) else None
        if name:
            authors.append(name)
    return ', '.join(authors)
# *********************

# DEMO PAGE
def demo():
    return toolkit.render(
        'home/demo.html',
        extra_vars={}
    )

# API PAGE
def api():
    return toolkit.render(
        'home/api.html',
        extra_vars={}
    )

# LDM REGISTER PAGE
def ldm_register():
    return toolkit.render(
        'home/ldm_register.html',
        extra_vars={}
    )

# LEGAL PAGES
def imprint_page():
    return toolkit.render(
        'home/imprint.html',
        extra_vars={}
    )


def accessibility_statement():
    return toolkit.render(
        'home/accessibility_statement.html',
        extra_vars={}
    )


def special_conditions_LDM():
    return toolkit.render(
        'home/special_conditions_LDM.html',
        extra_vars={}
    )


def data_privacy():
    return toolkit.render(
        'home/data_privacy.html',
        extra_vars={}
    )
# **********************************


class TibThemePlugin(plugins.SingletonPlugin, DefaultTranslation):
    plugins.implements(plugins.IConfigurer)
    plugins.implements(plugins.ITemplateHelpers)
    plugins.implements(plugins.IBlueprint)
    plugins.implements(plugins.ITranslation)
    plugins.implements(plugins.IActions)

    # IActions
    def get_actions(self):
        return {'user_create': actions.user_create}

    # ITranslation
    def i18n_domain(self):
        return 'ckanext-theme_ldm_tib'

    # IConfigurer
    def update_config(self, config_):
        toolkit.add_template_directory(config_, 'templates')
        toolkit.add_public_directory(config_, 'public')
        toolkit.add_resource('public/assets', 'ckanext-theme_ldm_tib')

    def update_config_schema(self, schema):
        ignore_missing = toolkit.get_validator('ignore_missing')
        boolean_validator = toolkit.get_validator('boolean_validator')
        unicode_safe = toolkit.get_validator('unicode_safe')

        schema.update({
            # This is a custom configuration option
            'tibtheme.legal_notices_enabled': [ignore_missing, boolean_validator],
            'tibtheme.show_cookies_alert':  [ignore_missing, boolean_validator],
            'tibtheme.legal_notices_TIB_terms_use_enabled': [ignore_missing, boolean_validator],
            'tibtheme.special_conditions_LDM_enabled': [ignore_missing, boolean_validator],
            'tibtheme.data_privacy_enabled': [ignore_missing, boolean_validator],
            'tibtheme.imprint_enabled': [ignore_missing, boolean_validator],
            'tibtheme.accessibility_statement_enabled':[ignore_missing, boolean_validator],
            'tibtheme.support_email': [ignore_missing, unicode_safe],
            'tibimport.updatedatasets_enabled': [ignore_missing, boolean_validator],
        })

        return schema

    def get_helpers(self):
        """Register the show_object_icon_in_package_item() function above as a template
        helper function.

        """
        # Template helper function names should begin with the name of the
        # extension they belong to, to avoid clashing with functions from
        # other extensions.
        return {
            'tibtheme_show_object_icon_in_package_item': show_object_icon_in_package_item,
            'tibtheme_is_dataset_menu_item_selected': is_dataset_menu_item_selected,
            'tibtheme_get_dataset_type_title': get_dataset_type_title,
            'tibtheme_get_legal_notice_link': get_legal_notice_link,
            'tibtheme_show_cookies_alert': show_cookies_alert,
            'tibtheme_is_matomo_enabled': is_matomo_plugin_enabled,
            'tibtheme_styled_header_enabled': styled_header_enabled,
            'tibtheme_styled_footer_enabled': styled_footer_enabled,
            'tibtheme_get_site_logo_filename': get_site_logo_filename,
            'tibtheme_support_email': support_email,
            'tibtheme_support_email_link': support_email_link,
            'tibtheme_obfuscated_mailto_link': obfuscated_mailto_link,
            'tibtheme_legal_notices_enabled': legal_notices_enabled,
            'tibtheme_legal_notices_TIB_terms_use_enabled': legal_notices_TIB_terms_use_enabled,
            'tibtheme_special_conditions_LDM_enabled': special_conditions_LDM_enabled,
            'tibtheme_data_privacy_enabled': data_privacy_enabled,
            'tibtheme_imprint_enabled': imprint_enabled,
            'tibtheme_accessibility_statement_enabled': accessibility_statement_enabled,
            'tibtheme_is_TIBservice_instance': is_TIBservice_instance,
            'tibtheme_default_instance_name': default_instance_name,
            'tibtheme_get_dataset_authors_string': get_dataset_authors_string,
            'tibtheme_tibimport_available': tibimport_available,
            'tibtheme_show_vdatasets_virtual_ribbon': show_vdatasets_virtual_ribbon,
            'tibtheme_show_vdatasets_virtual_source_ribbon': show_vdatasets_virtual_source_ribbon,
        }

     # IBlueprint
    def get_blueprint(self):
        """Return a Flask Blueprint object to be registered by the app."""

        # Create Blueprint for plugin
        blueprint = Blueprint(self.name, self.__module__)
        blueprint.template_folder = u'templates'
        # Add plugin url rules to Blueprint object
        rules = [
            (u'/imprint', 'imprint', imprint_page),
            (u'/accessibility_statement', 'accessibility_statement', accessibility_statement),
            (u'/special_conditions_LDM', 'special_conditions_LDM', special_conditions_LDM),
            (u'/data_privacy', 'data_privacy', data_privacy),
            (u'/demo', 'demo_page', demo),
            (u'/api', 'api_page', api),
            (u'/LDM-register', 'ldm_register', ldm_register),
        ]
        for rule in rules:
            blueprint.add_url_rule(*rule)

        return blueprint


def show_object_icon_in_package_item():
    """Return the value of the show_object_icon_in_package_item.
        To enable showing the icon in package lists, add this line to the
        [app:main] section of your CKAN config file::

          ckan.show_vdatasets_virtual_ribbon = True
     Returns ``False`` by default, if the setting is not in the config file.
    :rtype: bool
    """
    value = config.get('tibtheme.show_object_icon_in_package_item', True)
    value = toolkit.asbool(value)
    return value


def is_dataset_menu_item_selected():
    """True if the current request is under a dataset-type URL space."""
    segments = [s for s in request.path.split('/') if s]
    # Defensive: drop a leading locale segment (e.g. /de/dataset/...) in
    # case the i18n middleware hasn't already stripped it.
    if segments and segments[0] == h.lang():
        segments = segments[1:]
    return bool(segments) and segments[0] in DATASET_TYPE_TITLES


def get_dataset_type_title(dataset_type):
    title = DATASET_TYPE_TITLES.get(dataset_type)
    if title is None:
        return dataset_type
    return toolkit._(title)
