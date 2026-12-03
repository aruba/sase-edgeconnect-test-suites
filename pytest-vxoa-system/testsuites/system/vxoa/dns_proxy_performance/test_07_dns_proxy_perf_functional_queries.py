import pytest
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_07_dns_proxy_perf_functional_queries
]

class Test07DnsProxyPerfFunctionalQueries(TestCase, FlowsHelpers):
    """
    Steps:
        1. Query an IPv4 address for a host working with DNS Server A Record
        2. Query an authoritative name server working with DNS Server
        3. Query the canonical name for an alias working with DNS Server
        4. Query the start of a zone of authority with DNS Server

    Jira Id :-- VXOA-81165
    author: vikas
    Category/group:DNS Proxy
    Feature:DNS Proxy
    CFD: TE-1432
    Supported version: <redacted-ip>
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_used = self.drive_data['tgs']
        self.tg_sessions = createSpecificTgInfos(self.tg_used, 'full')
        self.query_file_name = self.drive_data['query_file'][0]

    def test_07_dns_proxy_perf_functional_queries(self):
        self.spsessions[2].execute("tunbug gZ")
        test_domain = "hazza.net"
        server1_domain = f"1.{test_domain}"

        self.step.genInfo(f"Using domain: {test_domain} for all DNS queries")
        self.step.genStep("Query an IPv4 address for a host (A record)")
        output_a = self.tg_sessions[0]['tgsess'].execute(f"dig {server1_domain} A")
        self.step.genInfo(f"A record query output: {output_a}")
        assert "ANSWER SECTION" in output_a, f"ANSWER SECTION not found in A record query for {server1_domain}"
        assert "status: NOERROR" in output_a, f"Expected status: NOERROR not found in A record query for {server1_domain}"
        assert "ANSWER: 1" in output_a, f"Expected ANSWER: 1 not found in A record query for {server1_domain}"
        a_record_pattern = re.search(r"IN\s+A\s+(\d+\.\d+\.\d+\.\d+)", output_a)
        assert a_record_pattern, f"IPv4 address not found in A record query for {server1_domain}"
        a_record_ip = a_record_pattern.group(1)
        self.step.genInfo(f"Server1 A record IP: {a_record_ip}")

        self.step.genStep("Query an authoritative name server (NS record)")
        output_ns = self.tg_sessions[0]['tgsess'].execute(f"dig {test_domain} NS")
        self.step.genInfo(f"NS record query output: {output_ns}")
        assert "ANSWER SECTION" in output_ns, f"ANSWER SECTION not found in NS record query for {test_domain}"
        assert "status: NOERROR" in output_ns, f"Expected status: NOERROR not found in NS record query for {test_domain}"
        assert "ANSWER: 1" in output_ns or "ANSWER: 2" in output_ns, f"Expected ANSWER: 1 or ANSWER: 2 not found in NS record query for {test_domain}"
        # Check that at least one NS record exists
        ns_records = re.findall(r"IN\s+NS\s+([a-zA-Z0-9.-]+)", output_ns)
        assert len(ns_records) > 0, f"No NS records found for {test_domain}"
        self.step.genInfo(f"NS records found: {', '.join(ns_records)}")

        self.step.genStep("3. Query the canonical name for an alias (CNAME record)")
        # Use www subdomain for CNAME query
        alias_domain = f"www.{test_domain}"
        output_cname = self.tg_sessions[0]['tgsess'].execute(f"dig {alias_domain} CNAME")
        self.step.genInfo(f"CNAME record query output: {output_cname}")
        assert "status: NOERROR" in output_cname, f"Expected status: NOERROR not found in CNAME record query for {alias_domain}"
        assert "ANSWER: 1" in output_cname, f"Expected ANSWER: 1 not found in CNAME record query for {alias_domain}"
        assert "ANSWER SECTION" in output_cname, f"ANSWER SECTION not found in CNAME record query for {alias_domain}"

        # 4. Query SOA record (start of authority)
        self.step.genStep("Query the start of authority (SOA record)")
        output_soa = self.tg_sessions[0]['tgsess'].execute(f"dig {test_domain} SOA")
        self.step.genInfo(f"SOA record query output: {output_soa}")
        # Verify expected output patterns for SOA record
        assert "ANSWER SECTION" in output_soa, f"ANSWER SECTION not found in SOA record query for {test_domain}"
        assert "status: NOERROR" in output_soa, f"Expected status: NOERROR not found in SOA record query for {test_domain}"
        assert "ANSWER: 1" in output_soa, f"Expected ANSWER: 1 not found in SOA record query for {test_domain}"
        # Check that the SOA record exists with proper format
        soa_record = re.search(r"IN\s+SOA\s+([a-zA-Z0-9.-]+)\s+([a-zA-Z0-9.-]+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)", output_soa)
        assert soa_record, f"SOA record not found or in unexpected format for {test_domain}"
        self.step.genInfo(f"SOA primary nameserver: {soa_record.group(1)}, email: {soa_record.group(2)}")

        self.step.genInfo("Successfully verified all DNS query types (A, NS, CNAME, SOA) for hazza.net domain")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
