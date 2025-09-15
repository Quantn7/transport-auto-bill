def get_column_name(con, table):
    """
    Get schema from a table in database

    """
    cur = con.cursor()

    table_col_cursor = cur.execute("""SELECT * FROM '%s' LIMIT 1""" % table)
    table_col = list(map(lambda x: x[0], table_col_cursor.description))

    return (f'{table}: {table_col}')
