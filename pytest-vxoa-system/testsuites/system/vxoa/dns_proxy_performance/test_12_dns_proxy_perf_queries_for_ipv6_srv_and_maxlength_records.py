import lab_credentials
import pytest
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_12_dns_proxy_perf_queries_for_ipv6_srv_and_maxlength_records
]

class Test12DnsProxyPerfQueriesForIpv6SrvAndMaxlengthRecords(TestCase, FlowsHelpers):
    """
    Steps:
        1. Query for IPv6 AAAA records
        2. Query for SRV (Service) records
        3. Query for maximum length domain name records
        4. Verify all queries are processed correctly by DNS proxy

    Jira Id :-- VXOA-81170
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

    def test_12_dns_proxy_perf_queries_for_ipv6_srv_and_maxlength_records(self):
        test_domain = "hazza.net"
        self.step.genInfo(f"Using domain: {test_domain} for all DNS queries")

        self.step.genStep("1. Query IPv6 address (AAAA) record")
        ipv6_domain = f"serverv6.{test_domain}"
        output_ipv6 = self.tg_sessions[0]['tgsess'].execute(f"dig {ipv6_domain} AAAA")
        self.step.genInfo(f"AAAA record query output: {output_ipv6}")
        assert "ANSWER SECTION" in output_ipv6, f"ANSWER SECTION not found in AAAA record query"
        assert "status: NOERROR" in output_ipv6, f"Expected status: NOERROR not found in AAAA record query"
        assert "ANSWER: 1" in output_ipv6, f"Expected ANSWER: 1 not found in AAAA record query"
        ipv6_record = re.search(r"IN\s+AAAA\s+([0-9a-f:]+)", output_ipv6)
        assert ipv6_record, f"AAAA record not found in query response"
        ipv6_address = ipv6_record.group(1)
        self.step.genInfo(f"AAAA record address: {ipv6_address}")
        assert (lab_credentials.get('ip6_0939')) == ipv6_address, f"Expected IPv6 address '<redacted-ip>' not found in AAAA record"

        self.step.genStep("2. Query service (SRV) record")
        srv_domain = f"_sips._tcp.vc.{test_domain}"
        output_srv = self.tg_sessions[0]['tgsess'].execute(f"dig {srv_domain} SRV")
        self.step.genInfo(f"SRV record query output: {output_srv}")
        assert "ANSWER SECTION" in output_srv, f"ANSWER SECTION not found in SRV record query"
        assert "status: NOERROR" in output_srv, f"Expected status: NOERROR not found in SRV record query"
        assert "ANSWER: 3" in output_srv, f"Expected ANSWER: 3 not found in SRV record query"

        # SRV record format: priority weight port target
        srv_record = re.search(r"IN\s+SRV\s+(\d+)\s+(\d+)\s+(\d+)\s+([a-zA-Z0-9.-]+)", output_srv)
        assert srv_record, f"SRV record not found in query response"
        priority = srv_record.group(1)
        weight = srv_record.group(2)
        port = srv_record.group(3)
        target = srv_record.group(4)
        self.step.genInfo(f"SRV record: Priority: {priority}, Weight: {weight}, Port: {port}, Target: {target}")

        self.step.genStep("3. Query address (A) record for maximum length domain name")
        # Maximum length domain name (63 characters per label)
        max_length_label = "abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijk"
        max_length_domain = f"{max_length_label}.{test_domain}"
        output_max_length = self.tg_sessions[0]['tgsess'].execute(f"dig {max_length_domain} A")
        self.step.genInfo(f"A record query output for maximum length domain: {output_max_length}")
        assert "ANSWER SECTION" in output_max_length, f"ANSWER SECTION not found in A record query for maximum length domain"
        assert "status: NOERROR" in output_max_length, f"Expected status: NOERROR not found in A record query for maximum length domain"
        assert "ANSWER: 1" in output_max_length, f"Expected ANSWER: 1 not found in A record query for maximum length domain"
        a_record = re.search(r"IN\s+A\s+(\d+\.\d+\.\d+\.\d+)", output_max_length)
        assert a_record, f"A record not found in query response for maximum length domain"
        ip_address = a_record.group(1)
        self.step.genInfo(f"A record IP address for maximum length domain: {ip_address}")
        assert (lab_credentials.get('ip_2693')) == ip_address, f"Expected IP address '<redacted-ip>' not found in A record for maximum length domain"
        self.step.genInfo("Successfully verified all DNS query types (AAAA, SRV, A for maximum length domain)")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
