#!/usr/bin/env python3
"""Check database and messaging names against platform rules.

Usage: python validate_name.py <kind> <name> [<name> ...] [options]

Pass sibling names together: the script also reports names that collide with
each other after truncation, case folding, or dot/underscore normalization.

ERROR  the platform rejects or silently changes the name (FAIL, exit code 1)
WARN   the platform accepts the name, but it has a known hazard or breaks a
       convention (PASS, exit code 0)
Exit code 2 means the command line itself is wrong.

Options:
  --existing NAME [NAME ...]  names already in the same scope, compared for
                              duplicates and collisions but not validated
  --sharded                   mongodb-namespace: apply the 235-byte limit
  --atlas-flex                mongodb-database, mongodb-namespace: apply the
                              38- and 95-byte limits of Atlas Free and Flex
  --                          treat everything after it as a name

snake-case and kebab-case check style only and know no platform limits.
The script never connects to a server.
"""

from __future__ import annotations

import re
import sys

# pg_get_keywords() on PostgreSQL 17, categories R and T: not usable as an
# unquoted table or column name.
POSTGRES_RESERVED = set(
    """
    all analyse analyze and any array as asc asymmetric authorization binary
    both case cast check collate collation column concurrently constraint
    create cross current_catalog current_date current_role current_schema
    current_time current_timestamp current_user default deferrable desc
    distinct do else end except false fetch for foreign freeze from full grant
    group having ilike in initially inner intersect into is isnull join
    lateral leading left like limit localtime localtimestamp natural not
    notnull null offset on only or order outer overlaps placing primary
    references returning right select session_user similar some symmetric
    system_user table tablesample then to trailing true union unique user
    using variadic verbose when where window with
    """.split()
)

# INFORMATION_SCHEMA.KEYWORDS on MySQL 8.4 where RESERVED = 1.
MYSQL_RESERVED = set(
    """
    accessible add all alter analyze and as asc asensitive before between
    bigint binary blob both by call cascade case change char character check
    collate column condition constraint continue convert create cross cube
    cume_dist current_date current_time current_timestamp current_user cursor
    database databases day_hour day_microsecond day_minute day_second dec
    decimal declare default delayed delete dense_rank desc describe
    deterministic distinct distinctrow div double drop dual each else elseif
    empty enclosed escaped except exists exit explain false fetch first_value
    float float4 float8 for force foreign from fulltext function generated get
    grant group grouping groups having high_priority hour_microsecond
    hour_minute hour_second if ignore in index infile inner inout insensitive
    insert int int1 int2 int3 int4 int8 integer intersect interval into
    io_after_gtids io_before_gtids is iterate join json_table key keys kill
    lag last_value lateral lead leading leave left like limit linear lines
    load localtime localtimestamp lock long longblob longtext loop
    low_priority match maxvalue mediumblob mediumint mediumtext middleint
    minute_microsecond minute_second mod modifies natural no_write_to_binlog
    not nth_value ntile null numeric of on optimize optimizer_costs option
    optionally or order out outer outfile over partition percent_rank
    precision primary procedure purge qualify range rank read read_write reads
    real recursive references regexp release rename repeat replace require
    resignal restrict return revoke right rlike row row_number rows schema
    schemas second_microsecond select sensitive separator set show signal
    smallint spatial specific sql sql_big_result sql_calc_found_rows
    sql_small_result sqlexception sqlstate sqlwarning ssl starting stored
    straight_join system table tablesample terminated then tinyblob tinyint
    tinytext to trailing trigger true undo union unique unlock unsigned update
    usage use using utc_date utc_time utc_timestamp values varbinary varchar
    varcharacter varying virtual when where while window with write xor
    year_month zerofill
    """.split()
)

# Words that are reserved in MySQL 9.7 but not in 8.4.
MYSQL_RESERVED_97 = {"external", "library"}

# AWS list "Reserved words in DynamoDB", checked 2026-12.
DYNAMODB_RESERVED = set(
    """
    abort absolute action add after agent aggregate all allocate alter
    analyze and any archive are array as asc ascii asensitive assertion
    asymmetric at atomic attach attribute auth authorization authorize auto
    avg back backup base batch before begin between bigint binary bit blob
    block boolean both breadth bucket bulk by byte call called calling
    capacity cascade cascaded case cast catalog char character check class
    clob close cluster clustered clustering clusters coalesce collate
    collation collection column columns combine comment commit compact
    compile compress condition conflict connect connection consistency
    consistent constraint constraints constructor consumed continue convert
    copy corresponding count counter create cross cube current cursor cycle
    data database date datetime day deallocate dec decimal declare default
    deferrable deferred define defined definition delete delimited depth
    deref desc describe descriptor detach deterministic diagnostics
    directories disable disconnect distinct distribute do domain double
    drop dump duration dynamic each element else elseif empty enable end
    equal equals error escape escaped eval evaluate exceeded except
    exception exceptions exclusive exec execute exists exit explain explode
    export expression extended external extract fail false family fetch
    fields file filter filtering final finish first fixed flattern float
    for force foreign format forward found free from full function
    functions general generate get glob global go goto grant greater group
    grouping handler hash have having heap hidden hold hour identified
    identity if ignore immediate import in including inclusive increment
    incremental index indexed indexes indicator infinite initially inline
    inner innter inout input insensitive insert instead int integer
    intersect interval into invalidate is isolation item items iterate join
    key keys lag language large last lateral lead leading leave left length
    less level like limit limited lines list load local localtime
    localtimestamp location locator lock locks log loged long loop lower
    map match materialized max maxlen member merge method metrics min minus
    minute missing mod mode modifies modify module month multi multiset
    name names national natural nchar nclob new next no none not null
    nullif number numeric object of offline offset old on online only
    opaque open operator option or order ordinality other others out outer
    output over overlaps override owner pad parallel parameter parameters
    partial partition partitioned partitions path percent percentile
    permission permissions pipe pipelined plan pool position precision
    prepare preserve primary prior private privileges procedure processed
    project projection property provisioning public put query quit quorum
    raise random range rank raw read reads real rebuild record recursive
    reduce ref reference references referencing regexp region reindex
    relative release remainder rename repeat replace request reset resignal
    resource response restore restrict result return returning returns
    reverse revoke right role roles rollback rollup routine row rows rule
    rules sample satisfies save savepoint scan schema scope scroll search
    second section segment segments select self semi sensitive separate
    sequence serializable session set sets shard share shared short show
    signal similar size skewed smallint snapshot some source space spaces
    sparse specific specifictype split sql sqlcode sqlerror sqlexception
    sqlstate sqlwarning start state static status storage store stored
    stream string struct style sub submultiset subpartition substring
    subtype sum super symmetric synonym system table tablesample temp
    temporary terminated text than then throughput time timestamp timezone
    tinyint to token total touch trailing transaction transform translate
    translation treat trigger trim true truncate ttl tuple type under undo
    union unique unit unknown unlogged unnest unprocessed unsigned until
    update upper url usage use user users using uuid vacuum value valued
    values varchar variable variance varint varying view views virtual void
    wait when whenever where while window with within without work wrapped
    write year zone
    """.split()
)

POSTGRES_SYSTEM_COLUMNS = {"tableoid", "xmin", "xmax", "cmin", "cmax", "ctid"}
# Unquoted, these are evaluated as functions instead of naming a column.
POSTGRES_VALUE_KEYWORDS = {
    "user", "current_user", "session_user", "system_user", "current_role",
    "current_catalog", "current_date", "current_time", "current_timestamp",
    "localtime", "localtimestamp",
}
SNAKE = r"[a-z][a-z0-9]*(_[a-z0-9]+)*"
KEBAB = r"[a-z0-9]+(-[a-z0-9]+)*"
# Published by Atlas; needs re.ASCII because Python's \w matches Unicode.
ATLAS_CLUSTER = r"[a-zA-Z0-9][a-zA-Z0-9-]{0,21}(?<!-)\w{0,42}"

Problems = tuple[list[str], list[str]]


def encode(name: str) -> bytes:
    # surrogatepass: undecodable argv bytes must be reported, not crash.
    return name.encode("utf-8", "surrogatepass")


def nbytes(name: str) -> int:
    return len(encode(name))


def printable(name: str) -> str:
    return "".join(ch if ch.isprintable() else ascii(ch)[1:-1] for ch in name)


def snake_case(name: str) -> Problems:
    ok = re.fullmatch(SNAKE, name)
    return ([] if ok else ["not lowercase snake_case starting with a letter"], [])


def kebab_case(name: str) -> Problems:
    return ([] if re.fullmatch(KEBAB, name) else ["not lowercase kebab-case"], [])


def postgres_stored(name: str) -> str:
    return encode(name)[:63].decode("utf-8", "ignore")


def postgres_base(name: str) -> Problems:
    """Rules shared by every PostgreSQL identifier."""
    errors, warnings = [], []
    size = nbytes(name)
    if size > 63:
        errors.append(
            f"{size} bytes; PostgreSQL keeps the first 63 and drops the rest with only a NOTICE: "
            f"{printable(postgres_stored(name))}"
        )
    if "\0" in name:
        errors.append("contains NUL")
    if not re.fullmatch(r"[a-z_\x80-\U0010ffff][a-z0-9_$\x80-\U0010ffff]*", name):
        warnings.append("needs double quotes everywhere (unquoted names fold to lowercase)")
    elif not name.isascii():
        warnings.append("non-ASCII; case folding depends on the server encoding and locale")
    if name.lower() in POSTGRES_VALUE_KEYWORDS:
        warnings.append(
            f"reserved keyword; unquoted {name.lower()} is a built-in value, so SELECT {name.lower()} "
            "silently ignores a column of that name"
        )
    elif name.lower() in POSTGRES_RESERVED:
        warnings.append("reserved keyword; must be quoted as a table or column name")
    return errors, warnings


def postgres_identifier(name: str) -> Problems:
    errors, warnings = postgres_base(name)
    if name.lower() in POSTGRES_SYSTEM_COLUMNS:
        warnings.append("system column name; rejected as a column even when quoted in lowercase")
    if name.lower().startswith("pg_"):
        warnings.append("pg_ prefix is rejected for schemas and roles and risky elsewhere")
    return errors, warnings


def postgres_table(name: str) -> Problems:
    errors, warnings = postgres_base(name)
    if name.lower().startswith("pg_"):
        warnings.append("pg_ prefix can collide with system catalogs")
    return errors, warnings


def postgres_column(name: str) -> Problems:
    errors, warnings = postgres_base(name)
    if name in POSTGRES_SYSTEM_COLUMNS:
        errors.append("system column name; rejected even when quoted")
    elif name.lower() in POSTGRES_SYSTEM_COLUMNS:
        warnings.append("system column name when unquoted; rejected without quotes")
    return errors, warnings


def postgres_schema(name: str) -> Problems:
    errors, warnings = postgres_base(name)
    if name.startswith("pg_"):
        errors.append("the pg_ prefix is reserved for system schemas")
    elif name.lower().startswith("pg_"):
        warnings.append("the pg_ prefix is rejected when this name is unquoted")
    return errors, warnings


def postgres_role(name: str) -> Problems:
    errors, warnings = postgres_base(name)
    if name.startswith("pg_"):
        errors.append("the pg_ prefix is reserved for system roles")
    elif name.lower().startswith("pg_"):
        warnings.append("the pg_ prefix is rejected when this name is unquoted")
    if name in {"public", "none"}:
        errors.append("reserved role name")
    return errors, warnings


def postgres_slot(name: str) -> Problems:
    errors = []
    if not re.fullmatch(r"[a-z0-9_]+", name):
        errors.append("replication slots allow only lowercase letters, digits, and underscore")
    if nbytes(name) > 63:
        errors.append(f"{nbytes(name)} bytes; the limit is 63")
    if name == "pg_conflict_detection":
        errors.append("reserved slot name")
    return errors, []


def mysql_identifier(name: str) -> Problems:
    errors, warnings = [], []
    if len(name) > 64:
        errors.append(f"{len(name)} characters; MySQL rejects identifiers over 64")
    if name.endswith(" "):
        errors.append("ends with a space")
    if any(ord(ch) > 0xFFFF or ch == "\0" for ch in name):
        errors.append("contains NUL or a supplementary Unicode character")
    if re.fullmatch(r"[0-9]+", name) or not re.fullmatch(r"[0-9A-Za-z_$\x80-\uffff]+", name):
        warnings.append("needs backticks")
    elif name.startswith("$"):
        warnings.append("a leading $ is deprecated in unquoted names")
    if not name.isascii():
        warnings.append("non-ASCII; less portable across clients and tools")
    if name.lower() in MYSQL_RESERVED:
        warnings.append("reserved word in MySQL 8.4; needs backticks")
    elif name.lower() in MYSQL_RESERVED_97:
        warnings.append("reserved word from MySQL 9.7; needs backticks after an upgrade")
    return errors, warnings


def mysql_table(name: str) -> Problems:
    errors, warnings = mysql_identifier(name)
    if name != name.lower():
        warnings.append("table name case behaves differently across operating systems")
    if 57 < len(name) <= 64:
        warnings.append(
            f"{len(name)} characters; an unnamed foreign key here fails because <table>_ibfk_1 exceeds 64"
        )
    return errors, warnings


def mysql_database(name: str) -> Problems:
    errors, warnings = mysql_identifier(name)
    if name != name.lower():
        warnings.append("database name case behaves differently across operating systems")
    if name.lower() in {"mysql", "information_schema", "performance_schema", "sys"}:
        errors.append("system schema; it already exists")
    return errors, warnings


def mysql_user(name: str) -> Problems:
    errors = [f"{len(name)} characters; MySQL user and role names allow 32"] if len(name) > 32 else []
    warnings = ["contains '@'; pass only the part before @'host'"] if "@" in name else []
    return errors, warnings


def mongodb_database(name: str, atlas_flex: bool = False) -> Problems:
    errors, warnings = [], []
    limit = 38 if atlas_flex else 63
    if nbytes(name) > limit:
        errors.append(f"{nbytes(name)} bytes; the limit is {limit}" + (" on Atlas Free and Flex" if atlas_flex else ""))
    elif nbytes(name) > 38:
        warnings.append(f"{nbytes(name)} bytes; Atlas Free and Flex clusters allow 38")
    if re.search(r'[/\\. "$\0]', name):
        errors.append("contains a character MongoDB forbids in database names")
    if re.search(r"[*<>:|?]", name):
        warnings.append("contains a character that is forbidden on Windows deployments")
    if name in {"admin", "local", "config"}:
        warnings.append("system database; do not use it for application data")
    return errors, warnings


def mongodb_collection(name: str) -> Problems:
    errors, warnings = [], []
    if "$" in name or "\0" in name:
        errors.append("contains $ or NUL")
    if name.startswith("."):
        errors.append("starts with '.'")
    if name.startswith("system.") or ".system." in name:
        errors.append("uses the reserved system. namespace")
    size = nbytes(name)
    if size > 253:  # 255 - 1 (shortest database name) - 1 (dot)
        errors.append(f"{size} bytes; <database>.<collection> allows 255 in total")
    elif size > 171:  # 235 - 63 (longest database name) - 1 (dot)
        warnings.append("check the total with mongodb-namespace: 255 bytes, or 235 when sharded")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*", name):
        warnings.append('needs db.getCollection("...") in mongosh')
    return errors, warnings


def mongodb_namespace(name: str, sharded: bool = False, atlas_flex: bool = False) -> Problems:
    database, dot, collection = name.partition(".")
    if not (database and dot and collection):
        return ["expected <database>.<collection>"], []
    errors, warnings = mongodb_database(database, atlas_flex)
    for found, extra in zip((errors, warnings), mongodb_collection(collection)):
        # The total below replaces the collection-only size estimates.
        found.extend(text for text in extra if "<database>.<collection>" not in text and "check the total" not in text)
    size = nbytes(name)
    limit, where = (95, "on Atlas Free and Flex") if atlas_flex else (235, "when sharded") if sharded else (255, "")
    if size > limit:
        errors.append(f"{size} bytes in total; the limit is {limit} {where}".rstrip())
    elif size > 235:
        warnings.append(f"{size} bytes in total; the collection cannot be sharded (limit 235)")
    return errors, warnings


def mongodb_field(name: str) -> Problems:
    errors, warnings = [], []
    if "\0" in name:
        errors.append("contains NUL")
    if name.startswith("$") or "." in name:
        warnings.append("a leading $ or a '.' prevents indexing and needs special operators")
    if name == "language":
        warnings.append("a self-managed $text index reads this field as its language override")
    return errors, warnings


def mongodb_variable(name: str) -> Problems:
    ok = re.fullmatch(r"[a-z\x80-\U0010ffff][A-Za-z0-9_\x80-\U0010ffff]*", name)
    return ([] if ok else ["must start with a lowercase or non-ASCII letter, then letters, digits, or _"], [])


def atlas_cluster(name: str) -> Problems:
    errors, warnings = [], []
    if not re.fullmatch(ATLAS_CLUSTER, name, re.ASCII):
        errors.append(
            "Atlas allows 64 characters from A-Z a-z 0-9 - _ with a letter or digit first, no hyphen after "
            "character 21, no trailing hyphen, and no underscore that is followed by a hyphen"
        )
    elif len(name) > 23:
        warnings.append("over 23 characters: only the first 23 count for uniqueness, and peering-only mode rejects it")
    return errors, warnings


def redis_key(name: str) -> Problems:
    warnings = []
    if re.search(r"[\s\x00-\x1f\x7f]", name):
        warnings.append("contains whitespace or control characters")
    if re.search(r"[*?\[\]\\]", name):
        warnings.append("contains a glob character, which must be escaped in SCAN and ACL patterns")
    start = name.find("{")
    if start != -1:
        end = name.find("}", start + 1)
        if end == -1:
            warnings.append("unclosed '{': Redis Cluster hashes the whole key, so there is no hash tag")
        elif end == start + 1:
            warnings.append("empty first '{}': Redis Cluster hashes the whole key and ignores later braces")
    if nbytes(name) > 256:
        warnings.append(f"{nbytes(name)} bytes; long keys cost memory in every entry")
    return [], warnings


def redis_function(name: str) -> Problems:
    ok = re.fullmatch(r"[A-Za-z0-9_]+", name)
    return ([] if ok else ["function and library names allow only letters, digits, and underscore"], [])


def redis_acl_user(name: str) -> Problems:
    errors = ["ACL user names cannot contain spaces or NUL"] if re.search(r"[ \t\n\v\f\r\0]", name) else []
    warnings = ["built-in user that unauthenticated connections use"] if name == "default" else []
    return errors, warnings


def kafka_topic(name: str) -> Problems:
    errors, warnings = [], []
    if name in {".", ".."}:
        errors.append("reserved name")
    if len(name) > 249:
        errors.append(f"{len(name)} characters; the limit is 249")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        errors.append("allowed characters are ASCII letters, digits, '.', '_', and '-'")
    if "." in name and "_" in name:
        warnings.append("mixes '.' and '_', which Kafka treats as the same character in collision checks")
    if name.startswith("__"):
        warnings.append("looks like a Kafka internal topic")
    return errors, warnings


def dynamodb_resource(name: str) -> Problems:
    ok = re.fullmatch(r"[A-Za-z0-9_.-]{3,255}", name)
    return ([] if ok else ["must be 3-255 characters from A-Z a-z 0-9 _ - ."], [])


def dynamodb_attribute(name: str, limit: int = 65535) -> Problems:
    errors, warnings = [], []
    if nbytes(name) > limit:
        errors.append(f"{nbytes(name)} bytes; the limit is {limit}")
    if name.lower() in DYNAMODB_RESERVED:
        warnings.append("reserved word; needs an expression attribute name (#alias) in expressions")
    elif not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name):
        warnings.append("use an expression attribute name (#alias) in expressions")
    return errors, warnings


def dynamodb_key_attribute(name: str) -> Problems:
    return dynamodb_attribute(name, limit=255)


KINDS = {
    "snake-case": snake_case,
    "kebab-case": kebab_case,
    "postgres-table": postgres_table,
    "postgres-column": postgres_column,
    "postgres-schema": postgres_schema,
    "postgres-role": postgres_role,
    "postgres-slot": postgres_slot,
    "postgres-identifier": postgres_identifier,
    "mysql-database": mysql_database,
    "mysql-table": mysql_table,
    "mysql-column": mysql_identifier,
    "mysql-user": mysql_user,
    "mysql-identifier": mysql_identifier,
    "mongodb-database": mongodb_database,
    "mongodb-collection": mongodb_collection,
    "mongodb-namespace": mongodb_namespace,
    "mongodb-field": mongodb_field,
    "mongodb-variable": mongodb_variable,
    "atlas-cluster": atlas_cluster,
    "redis-key": redis_key,
    "redis-function": redis_function,
    "redis-acl-user": redis_acl_user,
    "kafka-topic": kafka_topic,
    "dynamodb-table": dynamodb_resource,
    "dynamodb-index": dynamodb_resource,
    "dynamodb-attribute": dynamodb_attribute,
    "dynamodb-key-attribute": dynamodb_key_attribute,
}

FLAGS = {
    "--sharded": ("sharded", {"mongodb-namespace"}),
    "--atlas-flex": ("atlas_flex", {"mongodb-database", "mongodb-namespace"}),
}

# How each platform sees a name when it decides whether two names are equal.
# Each entry is (severity, normalize, reason).
POSTGRES_COLLISIONS = [
    ("ERROR", postgres_stored, "are identical after 63-byte truncation"),
    ("WARN", lambda n: postgres_stored(n).lower(), "are the same name when unquoted"),
]
MYSQL_CASE = [("WARN", str.lower, "differ only by case and are the same object where names are case-insensitive")]
COLLISIONS = {
    "postgres-table": POSTGRES_COLLISIONS,
    "postgres-column": POSTGRES_COLLISIONS,
    "postgres-schema": POSTGRES_COLLISIONS,
    "postgres-role": POSTGRES_COLLISIONS,
    "postgres-identifier": POSTGRES_COLLISIONS,
    "mysql-database": MYSQL_CASE,
    "mysql-table": MYSQL_CASE,
    "mysql-identifier": MYSQL_CASE,
    "mysql-column": [("ERROR", str.lower, "differ only by case; MySQL column names are case-insensitive")],
    "mongodb-database": [("ERROR", str.lower, "differ only by case, which MongoDB rejects")],
    "atlas-cluster": [("ERROR", lambda n: n[:23], "share their first 23 characters, which must be unique")],
    "redis-function": [("ERROR", str.lower, "differ only by case; Redis function names are case-insensitive")],
    "kafka-topic": [("ERROR", lambda n: n.replace(".", "_"), "collide: Kafka treats '.' and '_' as equal")],
}


def find_collisions(kind: str, names: list[str], existing: list[str]) -> list[tuple[str, str]]:
    found = []
    for name in dict.fromkeys(names):
        if name in existing:
            found.append(("ERROR", f"already exists: {printable(name)}"))
        if names.count(name) > 1:
            found.append(("WARN", f"given {names.count(name)} times; fails if both objects share a scope: {printable(name)}"))
    reported = set()
    for severity, normalize, reason in COLLISIONS.get(kind, []):
        groups: dict[str, list[str]] = {}
        for name in dict.fromkeys(names + existing):
            groups.setdefault(normalize(name), []).append(name)
        for group in groups.values():
            if len(group) > 1 and tuple(group) not in reported and not set(group).isdisjoint(names):
                reported.add(tuple(group))
                found.append((severity, f"names {reason}: {', '.join(map(printable, group))}"))
    return found


def parse(args: list[str]) -> tuple[list[str], list[str], dict[str, bool]]:
    kind, names, existing, flags = args[0], [], [], {}
    target = names
    for index, arg in enumerate(args[1:], start=1):
        if arg == "--":
            names.extend(args[index + 1:])
            break
        if arg == "--existing":
            target = existing
        elif arg in FLAGS:
            keyword, kinds = FLAGS[arg]
            if kind not in kinds:
                raise ValueError(f"{arg} applies only to: {', '.join(sorted(kinds))}")
            flags[keyword] = True
        elif arg.startswith("--"):
            raise ValueError(f"unknown option {arg} (put -- before a name that starts with --)")
        else:
            target.append(arg)
    if not names:
        raise ValueError("no name given")
    return names, existing, flags


def main(argv: list[str]) -> int:
    # A Windows cp1252 console cannot print every name; escape instead of crashing.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")

    if not argv or argv[0] not in KINDS:
        print(__doc__)
        print("Kinds:", ", ".join(KINDS))
        return 2
    kind = argv[0]
    try:
        names, existing, flags = parse(argv)
    except ValueError as error:
        print(f"usage error: {printable(str(error))}")
        return 2

    failed = False
    for name in names:
        errors, warnings = KINDS[kind](name, **flags) if name else (["empty name"], [])
        failed = failed or bool(errors)
        print(f"{'FAIL' if errors else 'PASS'}  {kind}: {printable(name)}  ({len(name)} chars, {nbytes(name)} bytes)")
        for text in errors:
            print(f"      ERROR {text}")
        for text in warnings:
            print(f"      WARN  {text}")

    for severity, text in find_collisions(kind, names, existing):
        failed = failed or severity == "ERROR"
        print(f"{'FAIL' if severity == 'ERROR' else 'WARN'}  {text}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
