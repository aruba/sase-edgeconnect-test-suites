import pytest
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_08_dns_proxy_perf_queries_for_mb_mg_mr_wks
]

class Test08DnsProxyPerfQueriesForMbMgMrWks(TestCase, FlowsHelpers):
    """
    Steps:
        1. Query for MB (Mailbox) records
        2. Query for MG (Mail Group) records
        3. Query for MR (Mail Rename) records
        4. Query for WKS (Well Known Service) records
        5. Verify all queries are processed correctly by DNS proxy

    Jira Id :-- VXOA-81166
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

    def test_08_dns_proxy_perf_queries_for_mb_mg_mr_wks(self):
        self.spsessions[2].execute("tunbug gZ")
        test_domain = "hazza.net"

        self.step.genInfo(f"Using domain: {test_domain} for all DNS queries")
        self.step.genStep("Query mailbox (MB) record")
        mb_domain = f"mb.{test_domain}"
        output_mb = self.tg_sessions[0]['tgsess'].execute(f"dig {mb_domain} MB")
        self.step.genInfo(f"MB record query output: {output_mb}")
        assert "ANSWER SECTION" in output_mb, f"ANSWER SECTION not found in MB record query for {mb_domain}"
        assert "status: NOERROR" in output_mb, f"Expected status: NOERROR not found in MB record query for {mb_domain}"
        assert "ANSWER: 1" in output_mb, f"Expected ANSWER: 1 not found in MB record query for {mb_domain}"
        mb_record = re.search(r"IN\s+MB\s+([a-zA-Z0-9.-]+)", output_mb)
        assert mb_record, f"MB record not found in query response for {mb_domain}"
        mb_target = mb_record.group(1)
        self.step.genInfo(f"MB record target: {mb_target}")

        self.step.genStep("Query mail group (MG) record")
        mg_domain = f"bind.{test_domain}"
        output_mg = self.tg_sessions[0]['tgsess'].execute(f"dig {mg_domain} MG")
        self.step.genInfo(f"MG record query output: {output_mg}")
        assert "ANSWER SECTION" in output_mg, f"ANSWER SECTION not found in MG record query for {mg_domain}"
        assert "status: NOERROR" in output_mg, f"Expected status: NOERROR not found in MG record query for {mg_domain}"
        assert "ANSWER: 1" in output_mg or "ANSWER: 2" in output_mg, f"Expected ANSWER: 1 or ANSWER: 2 not found in MG record query for {mg_domain}"
        mg_records = re.findall(r"IN\s+MG\s+([a-zA-Z0-9.-]+)", output_mg)
        assert len(mg_records) > 0, f"MG records not found in query response for {mg_domain}"
        self.step.genInfo(f"MG record targets: {', '.join(mg_records)}")

        self.step.genStep("Query mail rename (MR) record")
        mr_domain = f"postmaster.{test_domain}"
        output_mr = self.tg_sessions[0]['tgsess'].execute(f"dig {mr_domain} MR")
        self.step.genInfo(f"MR record query output: {output_mr}")
        assert "ANSWER SECTION" in output_mr, f"ANSWER SECTION not found in MR record query for {mr_domain}"
        assert "status: NOERROR" in output_mr, f"Expected status: NOERROR not found in MR record query for {mr_domain}"
        assert "ANSWER: 1" in output_mr, f"Expected ANSWER: 1 not found in MR record query for {mr_domain}"
        mr_record = re.search(r"IN\s+MR\s+([a-zA-Z0-9.-]+)", output_mr)
        assert mr_record, f"MR record not found in query response for {mr_domain}"
        mr_target = mr_record.group(1)
        self.step.genInfo(f"MR record target: {mr_target}")

        # 4. Query WKS record (well-known service)
        self.step.genStep("Query well-known service (WKS) record")
        wks_domain = f"telnettcp.{test_domain}"
        output_wks = self.tg_sessions[0]['tgsess'].execute(f"dig {wks_domain} WKS")
        self.step.genInfo(f"WKS record query output: {output_wks}")
        assert "ANSWER SECTION" in output_wks, f"ANSWER SECTION not found in WKS record query for {wks_domain}"
        assert "status: NOERROR" in output_wks, f"Expected status: NOERROR not found in WKS record query for {wks_domain}"
        assert "ANSWER: 1" in output_wks, f"Expected ANSWER: 1 not found in WKS record query for {wks_domain}"

        # Use a more flexible regex that just looks for the IP address
        # The WKS output often contains the IP followed by binary/hex data
        # rather than human-readable protocol and service
        wks_record = re.search(r"IN\s+WKS\s+(\d+\.\d+\.\d+\.\d+)", output_wks)
        assert wks_record, f"WKS record not found or in unexpected format for {wks_domain}"
        wks_ip = wks_record.group(1)
        self.step.genInfo(f"WKS record IP: {wks_ip}")

        # Check if the record contains any protocol info we can extract
        # This is optional as it may be in binary/hex format
        protocol_info = output_wks.split(wks_ip)[1].strip() if wks_ip in output_wks else ""
        self.step.genInfo(f"Additional WKS information: {protocol_info}")
        self.step.genInfo("Successfully verified all DNS query types (MB, MG, MR, WKS) for example.com domain")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
