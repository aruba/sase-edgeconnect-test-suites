import pytest
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_09_dns_proxy_perf_queries_for_ptr_hinfo_minfo_mx
]

class Test09DnsProxyPerfQueriesForPtrHinfoMinfoMx(TestCase, FlowsHelpers):
    """
    Steps:
        1. Query pointer (PTR) record for 6.130.example.com
        2. Query host information (HINFO) record for hinfo.example.com
        3. Query mailbox information (MINFO) record for minfo.example.com
        4. Query mail exchange (MX) record for mail.example.com

    Jira Id :-- VXOA-81167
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

    def test_09_dns_proxy_perf_queries_for_ptr_hinfo_minfo_mx(self):
        self.spsessions[2].execute("tunbug gZ")
        test_domain = "hazza.net"
        self.step.genInfo(f"Using domain: {test_domain} for all DNS queries")

        self.step.genStep("1. Query pointer (PTR) record")
        ptr_domain = f"6.130.{test_domain}"
        output_ptr = self.tg_sessions[0]['tgsess'].execute(f"dig {ptr_domain} PTR")
        self.step.genInfo(f"PTR record query output: {output_ptr}")
        assert "ANSWER SECTION" in output_ptr, f"ANSWER SECTION not found in PTR record query"
        assert "status: NOERROR" in output_ptr, f"Expected status: NOERROR not found in PTR record query"
        assert "ANSWER: 1" in output_ptr, f"Expected ANSWER: 1 not found in PTR record query"
        ptr_record = re.search(r"IN\s+PTR\s+([a-zA-Z0-9.-]+)", output_ptr)
        assert ptr_record, f"PTR record not found in query response"
        ptr_target = ptr_record.group(1)
        self.step.genInfo(f"PTR record target: {ptr_target}")

        self.step.genStep("2. Query host information (HINFO) record")
        hinfo_domain = f"hinfo.{test_domain}"
        output_hinfo = self.tg_sessions[0]['tgsess'].execute(f"dig {hinfo_domain} HINFO")
        self.step.genInfo(f"HINFO record query output: {output_hinfo}")
        assert "ANSWER SECTION" in output_hinfo, f"ANSWER SECTION not found in HINFO record query"
        assert "status: NOERROR" in output_hinfo, f"Expected status: NOERROR not found in HINFO record query"
        assert "ANSWER: 1" in output_hinfo, f"Expected ANSWER: 1 not found in HINFO record query"
        hinfo_record = re.search(r"IN\s+HINFO\s+\"([^\"]+)\"\s+\"([^\"]+)\"", output_hinfo)
        assert hinfo_record, f"HINFO record not found in query response"
        cpu_type = hinfo_record.group(1)
        os_type = hinfo_record.group(2)
        self.step.genInfo(f"HINFO record: CPU: {cpu_type}, OS: {os_type}")

        self.step.genStep("3. Query mailbox information (MINFO) record")
        minfo_domain = f"minfo.{test_domain}"
        output_minfo = self.tg_sessions[0]['tgsess'].execute(f"dig {minfo_domain} MINFO")
        self.step.genInfo(f"MINFO record query output: {output_minfo}")
        assert "ANSWER SECTION" in output_minfo, f"ANSWER SECTION not found in MINFO record query"
        assert "status: NOERROR" in output_minfo, f"Expected status: NOERROR not found in MINFO record query"
        assert "ANSWER: 1" in output_minfo, f"Expected ANSWER: 1 not found in MINFO record query"
        minfo_record = re.search(r"IN\s+MINFO\s+([a-zA-Z0-9.-]+)\s+([a-zA-Z0-9.-]+)", output_minfo)
        assert minfo_record, f"MINFO record not found in query response"
        responsible_mailbox = minfo_record.group(1)
        error_mailbox = minfo_record.group(2)
        self.step.genInfo(f"MINFO record: Responsible: {responsible_mailbox}, Error: {error_mailbox}")

        self.step.genStep("4. Query mail exchange (MX) record")
        mx_domain = f"mail.{test_domain}"
        output_mx = self.tg_sessions[0]['tgsess'].execute(f"dig {mx_domain} MX")
        self.step.genInfo(f"MX record query output: {output_mx}")
        assert "ANSWER SECTION" in output_mx, f"ANSWER SECTION not found in MX record query"
        assert "status: NOERROR" in output_mx, f"Expected status: NOERROR not found in MX record query"
        assert "ANSWER: 1" in output_mx, f"Expected ANSWER: 1 not found in MX record query"
        mx_record = re.search(r"IN\s+MX\s+(\d+)\s+([a-zA-Z0-9.-]+)", output_mx)
        assert mx_record, f"MX record not found in query response"
        mx_priority = mx_record.group(1)
        mx_target = mx_record.group(2)
        self.step.genInfo(f"MX record: Priority: {mx_priority}, Target: {mx_target}")

        app_output = self.spsessions[2].execute("tunbug gY")
        self.step.genInfo(f"Appliance DNS proxy logs: {app_output}")
        assert "Queries recvd from clients" in app_output, "No DNS queries received by appliance"
        self.step.genInfo("Successfully verified all DNS query types (PTR, HINFO, MINFO, MX)")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
