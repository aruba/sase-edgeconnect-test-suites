import pytest
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_10_dns_proxy_perf_queries_for_txt_rp_afsdb
]

class Test10DnsProxyPerfQueriesForTxtRpAfsdb(TestCase, FlowsHelpers):
    """
    Steps:
        1. Query text (TXT) record for location.hazza.net
        2. Query responsible person (RP) record for franklin.hazza.net
        3. Query Andrew File System Database (AFSDB) record for afsdb.hazza.net

    Jira Id :-- VXOA-81168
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

    def test_10_dns_proxy_perf_queries_for_txt_rp_afsdb(self):
        self.spsessions[2].execute("tunbug gZ")
        test_domain = "hazza.net"
        self.step.genInfo(f"Using domain: {test_domain} for all DNS queries")

        self.step.genStep("Query text (TXT) record")
        txt_domain = f"location.{test_domain}"
        output_txt = self.tg_sessions[0]['tgsess'].execute(f"dig {txt_domain} TXT")
        self.step.genInfo(f"TXT record query output: {output_txt}")
        assert "ANSWER SECTION" in output_txt, f"ANSWER SECTION not found in TXT record query"
        assert "status: NOERROR" in output_txt, f"Expected status: NOERROR not found in TXT record query"
        assert "ANSWER: 1" in output_txt, f"Expected ANSWER: 1 not found in TXT record query"
        txt_record = re.search(r'IN\s+TXT\s+"([^"]+)"', output_txt)
        assert txt_record, f"TXT record not found in query response"
        txt_content = txt_record.group(1)
        self.step.genInfo(f"TXT record content: {txt_content}")
        assert "San Jose, CA" in txt_content, f"Expected 'San Jose, CA' not found in TXT record"

        self.step.genStep("Query responsible person (RP) record")
        rp_domain = f"franklin.{test_domain}"
        output_rp = self.tg_sessions[0]['tgsess'].execute(f"dig {rp_domain} RP")
        self.step.genInfo(f"RP record query output: {output_rp}")
        assert "ANSWER SECTION" in output_rp, f"ANSWER SECTION not found in RP record query"
        assert "status: NOERROR" in output_rp, f"Expected status: NOERROR not found in RP record query"
        assert "ANSWER: 1" in output_rp, f"Expected ANSWER: 1 not found in RP record query"
        rp_record = re.search(r"IN\s+RP\s+([a-zA-Z0-9.-]+)\s+([a-zA-Z0-9.-]+)", output_rp)
        assert rp_record, f"RP record not found in query response"
        mailbox = rp_record.group(1)
        txt_reference = rp_record.group(2)
        self.step.genInfo(f"RP record: Mailbox: {mailbox}, TXT Reference: {txt_reference}")
        assert "franklin.hazza.net" in mailbox, f"Expected mailbox 'franklin.hazza.net' not found in RP record"
        assert "admin.hazza.net" in txt_reference, f"Expected TXT reference 'admin.hazza.net' not found in RP record"

        self.step.genStep("Query Andrew File System Database (AFSDB) record")
        afsdb_domain = f"afsdb.{test_domain}"
        output_afsdb = self.tg_sessions[0]['tgsess'].execute(f"dig {afsdb_domain} AFSDB")
        self.step.genInfo(f"AFSDB record query output: {output_afsdb}")
        assert "ANSWER SECTION" in output_afsdb, f"ANSWER SECTION not found in AFSDB record query"
        assert "status: NOERROR" in output_afsdb, f"Expected status: NOERROR not found in AFSDB record query"
        assert "ANSWER: 1" in output_afsdb, f"Expected ANSWER: 1 not found in AFSDB record query"
        afsdb_record = re.search(r"IN\s+AFSDB\s+(\d+)\s+([a-zA-Z0-9.-]+)", output_afsdb)
        assert afsdb_record, f"AFSDB record not found in query response"
        subtype = afsdb_record.group(1)
        hostname = afsdb_record.group(2)
        self.step.genInfo(f"AFSDB record: Subtype: {subtype}, Hostname: {hostname}")
        assert "1" == subtype, f"Expected subtype '1' not found in AFSDB record"
        assert "database1.hazza.net" in hostname, f"Expected hostname 'database1.hazza.net' not found in AFSDB record"

        app_output = self.spsessions[2].execute("tunbug gY")
        self.step.genInfo(f"Appliance DNS proxy logs: {app_output}")
        assert "Queries recvd from clients" in app_output, "No DNS queries received by appliance"
        self.step.genInfo("Successfully verified all DNS query types (TXT, RP, AFSDB)")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
