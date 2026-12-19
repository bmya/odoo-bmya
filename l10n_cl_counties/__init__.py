from . import models


def post_init_hook(env):
    env['res.partner']._l10n_cl_fill_missing_city()
