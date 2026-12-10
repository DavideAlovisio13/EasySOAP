#!/usr/bin/env python3
"""Verify the synthetic reference WSDL of T-002 (offline, no network).

Usage (from any directory, isolated mode):
    python3 -I docs/tasks/T-002/strumenti/verifica_wsdl_riferimento.py [--write-sums]

Checks:
  1. every XML file is below the size limit, well formed and has no DTD /
     entities (defusedxml);
  2. the WSDL and the XSD declare themselves SYNTHETIC (header + namespace)
     and carry the expected version;
  3. only read operations (Get*) exist, exactly the 5 expected ones;
  4. both SOAP 1.2 and SOAP 1.1 bindings cover all operations;
  5. every endpoint is HTTPS on the placeholder host example.invalid;
  6. no credential-like content; authentication order in the WSDL policy
     comment follows the specification (mTLS, X.509 signature, UsernameToken);
  7. the XSD compiles (lxml, entities/network/DTD disabled); there is one valid
     example for each operation response and for the fault; every example root
     is a global XSD element; malformed examples are rejected (including bidi
     and format characters that old Unicode tables in libxml2 do not put in
     \\p{Cf}); files rejected by defusedxml are never passed to lxml, and each
     example is checked in isolation so one error does not stop the others;
  8. SHA256SUMS matches the files. With --write-sums it is rewritten, but only
     if all the other checks passed.
Parsing or compilation errors are reported as FAIL lines, never as tracebacks.
Exit code 0 if all checks pass, 1 otherwise.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

try:
    from defusedxml import ElementTree as DET  # forbid_dtd/entities/external
    from lxml import etree
except ImportError as exc:  # pragma: no cover - environment problem
    print(f"FAIL missing dependency: {exc}")
    print("\nFAIL: 1 failure(s)")
    sys.exit(1)

BASE = Path(__file__).resolve().parent.parent / "allegati" / "wsdl-riferimento"
WSDL = BASE / "cnc-gateway-riferimento.wsdl"
XSD = BASE / "cnc-gateway-riferimento.xsd"
EXAMPLES = BASE / "esempi"
SUMS = BASE / "SHA256SUMS"

VERSION = "1.0.2-synthetic"
STALE_VERSIONS = ("1.0.0-synthetic", "1.0.1-synthetic")
MAX_FILE_BYTES = 4 * 1024 * 1024  # same limit recommended for the agent (README, B-2)

NS = {
    "wsdl": "http://schemas.xmlsoap.org/wsdl/",
    "soap": "http://schemas.xmlsoap.org/wsdl/soap/",
    "soap12": "http://schemas.xmlsoap.org/wsdl/soap12/",
    "xs": "http://www.w3.org/2001/XMLSchema",
}
TNS = "urn:example:easysoap:synthetic-reference:cnc-gateway:v1"
EXPECTED_OPS = {
    "GetMachineIdentity",
    "GetMachineState",
    "GetActiveAlarms",
    "GetPartCounters",
    "GetParameter",
}
FORBIDDEN_OP = re.compile(
    r"(set|write|put|update|delete|start|stop|move|jog|reset|upload|download|send|load|execute|cycle)",
    re.I,
)
CREDENTIAL = re.compile(
    r"(BEGIN [A-Z ]*PRIVATE KEY|BEGIN CERTIFICATE|password\s*[=:]|<[^>]*Password[^>]*>[^<]+<)",
    re.I,
)

failures: list[str] = []


def check(cond: bool, msg: str) -> bool:
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)
    return cond


def short(exc: BaseException) -> str:
    text = f"{type(exc).__name__}: {exc}"
    return text if len(text) <= 300 else text[:300] + "..."


def safe_lxml_parser() -> etree.XMLParser:
    return etree.XMLParser(
        resolve_entities=False, no_network=True, load_dtd=False, dtd_validation=False, huge_tree=False
    )


def files_for_sums() -> list[Path]:
    return [WSDL, XSD] + sorted(EXAMPLES.glob("*.xml"))


def q(local: str) -> str:
    return f"{{{TNS}}}{local}"


# ---------------------------------------------------------------- negatives
ALARM_OK = (
    "<alarm><alarmId>x</alarmId><code>1</code><severity>INFO</severity><message>m</message>"
    "<raisedAt>2026-12-10T09:30:00Z</raisedAt><acknowledged>false</acknowledged></alarm>"
)


def state_with(program: str = "", overrides: str = "") -> str:
    return (
        f'<GetMachineStateResponse xmlns="{TNS}"><state><machineId>A</machineId>'
        "<timestamp>2026-12-10T09:30:00Z</timestamp><mode>AUTOMATIC</mode><execution>ACTIVE</execution>"
        f"{program}{overrides}</state></GetMachineStateResponse>"
    )


def overrides_feed(value: str) -> str:
    return state_with(overrides=f"<overrides><feedPercent>{value}</feedPercent><spindlePercent>100</spindlePercent></overrides>")


def program_block(value: str) -> str:
    return state_with(program=f"<activeProgram><name>O1</name><blockNumber>{value}</blockNumber></activeProgram>")


def machine_req(mid: str) -> str:
    return f'<GetMachineState xmlns="{TNS}"><machineId>{mid}</machineId></GetMachineState>'


def param_req(name: str) -> str:
    return f'<GetParameter xmlns="{TNS}"><machineId>A</machineId><name>{name}</name></GetParameter>'


def alarm_with(alarm_id: str, code: str = "1") -> str:
    return (
        f'<GetActiveAlarmsResponse xmlns="{TNS}"><timestamp>2026-12-10T09:30:00Z</timestamp>'
        f"<alarm><alarmId>{alarm_id}</alarmId><code>{code}</code><severity>INFO</severity><message>m</message>"
        "<raisedAt>2026-12-10T09:30:00Z</raisedAt><acknowledged>false</acknowledged></alarm>"
        "</GetActiveAlarmsResponse>"
    )


def alarm_full(message: str = "m", language: str = "") -> str:
    lang = f"<language>{language}</language>" if language else ""
    return (
        f'<GetActiveAlarmsResponse xmlns="{TNS}"><timestamp>2026-12-10T09:30:00Z</timestamp>'
        f"<alarm><alarmId>x</alarmId><code>1</code><severity>INFO</severity><message>{message}</message>{lang}"
        "<raisedAt>2026-12-10T09:30:00Z</raisedAt><acknowledged>false</acknowledged></alarm>"
        "</GetActiveAlarmsResponse>"
    )


def counter_with(value: str, target: str = "") -> str:
    tgt = f"<target>{target}</target>" if target else ""
    return (
        f'<GetPartCountersResponse xmlns="{TNS}">'
        f"<counter><name>PEZZI</name><kind>PART_COUNT</kind><value>{value}</value>{tgt}"
        "<timestamp>2026-12-10T09:30:00Z</timestamp></counter></GetPartCountersResponse>"
    )


def identity_with(manufacturer: str) -> str:
    return (
        f'<GetMachineIdentityResponse xmlns="{TNS}"><identity><machineId>A</machineId>'
        f"<manufacturer>{manufacturer}</manufacturer><model>M</model><firmwareVersion>1</firmwareVersion>"
        "<serialNumber>S</serialNumber><gatewayProduct>G</gatewayProduct><gatewayVersion>1</gatewayVersion>"
        "</identity></GetMachineIdentityResponse>"
    )


BIDI_EXTRA = (0x2066, 0x2067, 0x2068, 0x2069, 0x061C, 0x2028, 0x2029, 0x180E, 0x2064)

NEGATIVES = {
    "invalid enum": state_with().replace("<mode>AUTOMATIC</mode>", "<mode>TURBO</mode>"),
    "machineId too long": machine_req("A" * 65),
    "machineId bad chars": machine_req("A;rm"),
    "machineId '..'": machine_req(".."),
    "machineId 'a..b'": machine_req("a..b"),
    "machineId leading dot": machine_req(".hidden"),
    "machineId leading dash": machine_req("-x"),
    "machineId with slash": machine_req("a/b"),
    "machineId empty": machine_req(""),
    "ParameterName leading '/'": param_req("/etc/passwd"),
    "ParameterName '../x'": param_req("../x"),
    "ParameterName 'a/../b'": param_req("a/../b"),
    "ParameterName backslash": param_req("a\\b"),
    "too many alarms": f'<GetActiveAlarmsResponse xmlns="{TNS}"><timestamp>2026-12-10T09:30:00Z</timestamp>'
    + ALARM_OK * 257
    + "</GetActiveAlarmsResponse>",
    "override out of range": overrides_feed("999"),
    "override 3 decimals": overrides_feed("99.951"),
    "override 100000 digits": overrides_feed("50." + "1" * 99998),
    "override 100000 leading zeros": overrides_feed("0" * 99997 + "100"),
    "blockNumber 100000 digits": program_block("9" * 100000),
    "blockNumber above unsignedInt": program_block("4294967296"),
    "blockNumber 100000 leading zeros": program_block("0" * 99997 + "120"),
    "alarmId empty": alarm_with(""),
    "alarm code empty": alarm_with("x", code=""),
    "alarmId with TAB (control char)": alarm_with("x&#x9;y"),
    "alarmId with CR/LF": alarm_with("x&#xD;&#xA;FAKE"),
    "alarmId with C1 control": alarm_with("x&#x85;y"),
    "manufacturer with bidi override": identity_with("abc&#x202E;fed"),
    "manufacturer empty": identity_with(""),
    # N-1: characters missing from old \p{Cf} tables (libxml2 2.14) + line/paragraph separators
    **{f"alarmId (IdText) with U+{cp:04X}": alarm_with(f"x&#x{cp:X};y") for cp in BIDI_EXTRA},
    **{f"message (LongText) with U+{cp:04X}": alarm_full(message=f"m&#x{cp:X};n") for cp in BIDI_EXTRA},
    # R-2: counters with leading zeros / too many digits
    "counter value 100000 leading zeros": counter_with("0" * 99997 + "123"),
    "counter target 100000 leading zeros": counter_with("1", target="0" * 99997 + "123"),
    "counter value 20 digits": counter_with("0" + "1" * 19),
    # R-3: IdText made only of spaces / NBSP
    "alarmId only spaces": alarm_with("   "),
    "manufacturer only NBSP": identity_with("&#xA0;&#xA0;"),
    "manufacturer only ideographic space": identity_with("&#x3000;"),
    # R-4: language longer than 35 characters
    "alarm language 36 chars": alarm_full(language="en-" + "-".join(["abcdefgh"] * 3) + "-abcdef"),
}

POSITIVE_EDGES = {
    "override 300": overrides_feed("300"),
    "override 99.95": overrides_feed("99.95"),
    "blockNumber 4294967295": program_block("4294967295"),
    "machineId 64 chars with single dots": machine_req("a." * 31 + "bc"),
    "ParameterName with path-like segments": param_req("AXIS[1]/LIMIT.MAX"),
    "counter value 19 digits (long max)": counter_with("9223372036854775807"),
    "counter value negative": counter_with("-5", target="100"),
    "alarmId with inner space": alarm_with("ALM 1"),
    "manufacturer with NBSP inside": identity_with("ACME&#xA0;Srl"),
    "alarm message with LF and accented text": alarm_full(message="riga 1&#xA;però riga 2"),
    "alarm language it-IT": alarm_full(language="it-IT"),
    "alarm language 35 chars": alarm_full(language="en-" + "-".join(["abcdefgh"] * 3) + "-abcde"),
}


# --------------------------------------------------------------------- main
def run() -> None:
    xml_files = files_for_sums()

    # 1. size, well formed, no DTD / entities, no credentials
    texts: dict[Path, str] = {}
    defused_ok: set[Path] = set()
    for f in xml_files:
        if not check(f.is_file(), f"{f.name}: file present"):
            continue
        size = f.stat().st_size
        check(size <= MAX_FILE_BYTES, f"{f.name}: size {size} <= {MAX_FILE_BYTES} bytes")
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            check(False, f"{f.name}: cannot read as UTF-8 ({short(exc)})")
            continue
        texts[f] = text
        check("<!DOCTYPE" not in text and "<!ENTITY" not in text, f"{f.name}: no DOCTYPE/ENTITY")
        try:
            DET.parse(str(f), forbid_dtd=True, forbid_entities=True, forbid_external=True)
            check(True, f"{f.name}: well formed (defusedxml, DTD forbidden)")
            defused_ok.add(f)
        except Exception as exc:  # noqa: BLE001
            check(False, f"{f.name}: parse error ({short(exc)})")
        check(not CREDENTIAL.search(text), f"{f.name}: no credential-like content")

    if WSDL not in defused_ok or XSD not in defused_ok:
        check(False, "WSDL and XSD readable and accepted by defusedxml: cannot continue")
        return
    wtext, xtext = texts[WSDL], texts[XSD]

    try:
        wroot = DET.parse(str(WSDL), forbid_dtd=True, forbid_entities=True, forbid_external=True).getroot()
        xroot = DET.parse(str(XSD), forbid_dtd=True, forbid_entities=True, forbid_external=True).getroot()
    except Exception as exc:  # noqa: BLE001
        check(False, f"WSDL/XSD parse: cannot continue ({short(exc)})")
        return

    # 2. synthetic markers and version
    check("SYNTHETIC REFERENCE WSDL - NOT A REAL PRODUCT" in wtext[:400], "WSDL header declares SYNTHETIC")
    check("SYNTHETIC REFERENCE SCHEMA - NOT A REAL PRODUCT" in xtext[:400], "XSD header declares SYNTHETIC")
    check(wroot.get("targetNamespace") == TNS and "synthetic-reference" in TNS, "WSDL targetNamespace is synthetic")
    check(xroot.get("targetNamespace") == TNS, "XSD targetNamespace matches WSDL")
    check(xroot.get("version") == VERSION, f"XSD version = {VERSION}")
    wdoc = wroot.find("wsdl:documentation", NS)
    check(wdoc is not None and VERSION in (wdoc.text or ""), f"WSDL documentation mentions {VERSION}")
    for stale in STALE_VERSIONS:
        check(stale not in wtext and stale not in xtext, f"no stale version {stale}")

    imports = wroot.findall("wsdl:types/xs:schema/xs:import", NS)
    check(
        len(imports) == 1
        and imports[0].get("namespace") == TNS
        and (BASE / imports[0].get("schemaLocation", "")).is_file(),
        "WSDL xs:import points to the local XSD",
    )

    # 3. operations
    ops = {o.get("name") for o in wroot.findall("wsdl:portType/wsdl:operation", NS)}
    check(ops == EXPECTED_OPS, f"portType operations = {sorted(o or '' for o in ops)}")
    check(all(o and o.startswith("Get") and not FORBIDDEN_OP.search(o[3:]) for o in ops), "only read operations")

    msgs = {m.get("name"): m for m in wroot.findall("wsdl:message", NS)}
    xsd_elements = {e.get("name") for e in xroot.findall("xs:element", NS)}
    for op in wroot.findall("wsdl:portType/wsdl:operation", NS):
        for io in ("input", "output", "fault"):
            for ref in op.findall(f"wsdl:{io}", NS):
                mname = (ref.get("message") or ":").split(":", 1)[-1]
                ok = mname in msgs
                if ok:
                    part = msgs[mname].find("wsdl:part", NS)
                    elem = ((part.get("element") if part is not None else None) or ":").split(":", 1)[-1]
                    ok = elem in xsd_elements
                check(ok, f"{op.get('name')}/{io} -> message {mname} -> element defined in XSD")

    # 4. bindings
    kinds = set()
    for b in wroot.findall("wsdl:binding", NS):
        if b.find("soap12:binding", NS) is not None:
            kinds.add("soap12")
        if b.find("soap:binding", NS) is not None:
            kinds.add("soap11")
        bops = {o.get("name") for o in b.findall("wsdl:operation", NS)}
        check(bops == EXPECTED_OPS, f"binding {b.get('name')} covers all operations")
    check(kinds == {"soap12", "soap11"}, "SOAP 1.2 and SOAP 1.1 bindings present")

    # 5. endpoints
    addrs = [a.get("location") or "" for a in wroot.iter() if isinstance(a.tag, str) and a.tag.endswith("}address")]
    check(len(addrs) == 2, f"two service ports ({len(addrs)})")
    check(all(a.startswith("https://example.invalid/") for a in addrs), "all endpoints https://example.invalid/")
    check("http://example" not in wtext, "no plain-HTTP endpoint")

    # 6. authentication order (M-3): mTLS -> WS-Security X.509 signature -> UsernameToken
    policy = wtext[wtext.find("Autenticazione, in ordine di preferenza") :]
    pos = [policy.find(k) for k in ("1. mTLS", "2. se il server non supporta mTLS: WS-Security con firma X.509", "3. solo se")]
    check(
        policy != wtext and all(p >= 0 for p in pos) and pos == sorted(pos) and "UsernameToken" in policy[pos[2] :],
        "WSDL policy: auth order mTLS > WS-Security X.509 signature + timestamp > UsernameToken digest",
    )

    # 7. XSD compiles, examples, negatives
    try:
        schema = etree.XMLSchema(etree.parse(str(XSD), safe_lxml_parser()))
    except (etree.XMLSyntaxError, etree.XMLSchemaParseError, OSError) as exc:
        check(False, f"XSD compiles ({short(exc)})")
        return
    check(True, "XSD compiles (lxml, safe parser)")

    examples = sorted(EXAMPLES.glob("*.xml"))
    roots: dict[str, str] = {}
    for f in examples:
        if f not in defused_ok:
            check(False, f"example {f.name}: rejected by defusedxml, not passed to lxml")
            continue
        try:
            doc = etree.parse(str(f), safe_lxml_parser())
            root = doc.getroot()
            roots[f.name] = root.tag
            check(
                root.tag.startswith(f"{{{TNS}}}") and etree.QName(root).localname in xsd_elements,
                f"example {f.name}: root {etree.QName(root).localname} is a global XSD element",
            )
            ok = schema.validate(doc)
            check(ok, f"example {f.name} valid" + ("" if ok else f": {schema.error_log.last_error}"))
        except Exception as exc:  # noqa: BLE001 - one bad example must not stop the others
            check(False, f"example {f.name} checked ({short(exc)})")

    found = set(roots.values())
    for op in sorted(EXPECTED_OPS):
        check(q(op + "Response") in found, f"example present for operation {op} (root {op}Response)")
    check(q("ServiceFault") in found, "example present for the fault (root ServiceFault)")
    check(any(q(op) in found for op in EXPECTED_OPS), "at least one request example present")

    for name, xml in NEGATIVES.items():
        try:
            doc = etree.fromstring(xml.encode(), safe_lxml_parser())
            check(not schema.validate(doc), f"negative example rejected: {name}")
        except etree.XMLSyntaxError as exc:
            check(False, f"negative example '{name}' is well formed XML ({short(exc)})")
        except Exception as exc:  # noqa: BLE001
            check(False, f"negative example '{name}' checked ({short(exc)})")

    for name, xml in POSITIVE_EDGES.items():
        try:
            doc = etree.fromstring(xml.encode(), safe_lxml_parser())
            ok = schema.validate(doc)
            check(ok, f"edge example accepted: {name}" + ("" if ok else f": {schema.error_log.last_error}"))
        except etree.XMLSyntaxError as exc:
            check(False, f"edge example '{name}' is well formed XML ({short(exc)})")
        except Exception as exc:  # noqa: BLE001
            check(False, f"edge example '{name}' checked ({short(exc)})")

    print(f"     ({len(NEGATIVES)} negative examples, {len(POSITIVE_EDGES)} edge examples)")


def sums_step() -> None:
    xml_files = [f for f in files_for_sums() if f.is_file()]
    lines = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(BASE).as_posix()}" for f in xml_files]
    expected = "\n".join(lines) + "\n"
    if "--write-sums" in sys.argv:
        if failures:
            check(False, f"--write-sums refused: {len(failures)} other check(s) failed, SHA256SUMS left unchanged")
        else:
            SUMS.write_text(expected, encoding="utf-8")
            print(f"wrote {SUMS}")
    current = SUMS.read_text(encoding="utf-8") if SUMS.is_file() else ""
    check(current == expected, "SHA256SUMS matches files")


def main() -> int:
    try:
        run()
    except Exception as exc:  # noqa: BLE001 - report, never traceback
        check(False, f"unexpected error during checks ({short(exc)})")
    try:
        sums_step()
    except Exception as exc:  # noqa: BLE001
        check(False, f"unexpected error during SHA256SUMS step ({short(exc)})")
    print(f"\n{'PASS' if not failures else 'FAIL'}: {len(failures)} failure(s)")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
