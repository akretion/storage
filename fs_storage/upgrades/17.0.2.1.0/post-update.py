# Copyright 2025 XCG
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).
def _column_exists(cr, column):
    cr.execute(
        "SELECT true FROM pg_attribute WHERE attrelid = 'fs_storage'::regclass AND "
        "attname = %s AND NOT attisdropped;",
        (column,),
    )
    return bool(cr.fetchall())


def migrate(cr, version):
    if not _column_exists(cr, "check_connection_method"):
        return
    # 'server_env_defaults' is provided by the 'fs_storage_environment' module,
    # which the upgrade script of 17.0.2.1.2 installs. Create the column when
    # the module is not installed yet: keeping the value in the old column
    # would lose it, as the model no longer reads it once the module is loaded.
    if not _column_exists(cr, "server_env_defaults"):
        cr.execute("ALTER TABLE fs_storage ADD COLUMN server_env_defaults text")
    cr.execute(
        """UPDATE fs_storage
        SET server_env_defaults = (('{"x_check_connection_method_env_default": "' ||
        check_connection_method || '"}')::jsonb ||
        COALESCE(server_env_defaults, '{}')::jsonb)::text
        WHERE check_connection_method IS NOT NULL;"""
    )
    # clean up
    cr.execute("ALTER TABLE fs_storage DROP COLUMN check_connection_method;")
