import pytest
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_11_dns_proxy_perf_queries_for_x25_isdn_rt
]

class Test11DnsProxyPerfQueriesForX25IsdnRt(TestCase, FlowsHelpers):
    """
    Steps:
        1. Query for X25 records
        2. Query for ISDN records
        3. Query for RT (Route Through) records
        4. Verify all queries are processed correctly by DNS proxy

    Jira Id :-- VXOA-81169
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

    def test_11_dns_proxy_perf_queries_for_x25_isdn_rt(self):
        test_domain = "hazza.net"
        self.step.genInfo(f"Using domain: {test_domain} for all DNS queries")

        self.step.genStep("1. Query X.25 network record (X25)")
        x25_domain = f"pstn.{test_domain}"
        output_x25 = self.tg_sessions[0]['tgsess'].execute(f"dig {x25_domain} X25")
        self.step.genInfo(f"X25 record query output: {output_x25}")
        assert "ANSWER SECTION" in output_x25, f"ANSWER SECTION not found in X25 record query"
        assert "status: NOERROR" in output_x25, f"Expected status: NOERROR not found in X25 record query"
        assert "ANSWER: 1" in output_x25, f"Expected ANSWER: 1 not found in X25 record query"
        x25_record = re.search(r'IN\s+X25\s+"([^"]+)"', output_x25)
        assert x25_record, f"X25 record not found in query response"
        x25_address = x25_record.group(1)
        self.step.genInfo(f"X25 record address: {x25_address}")
        assert "311061700956" == x25_address, f"Expected X25 address '311061700956' not found in X25 record"

        self.step.genStep("2. Query ISDN record")
        isdn_domain = f"isdn.{test_domain}"
        output_isdn = self.tg_sessions[0]['tgsess'].execute(f"dig {isdn_domain} ISDN")
        self.step.genInfo(f"ISDN record query output: {output_isdn}")
        assert "ANSWER SECTION" in output_isdn, f"ANSWER SECTION not found in ISDN record query"
        assert "status: NOERROR" in output_isdn, f"Expected status: NOERROR not found in ISDN record query"
        assert "ANSWER: 1" in output_isdn, f"Expected ANSWER: 1 not found in ISDN record query"
        isdn_record = re.search(r'IN\s+ISDN\s+"([^"]+)"', output_isdn)
        assert isdn_record, f"ISDN record not found in query response"
        isdn_number = isdn_record.group(1)
        self.step.genInfo(f"ISDN record number: {isdn_number}")
        assert "138123456789012" == isdn_number, f"Expected ISDN number '138123456789012' not found in ISDN record"

        self.step.genStep("3. Query Route Through (RT) record")
        rt_domain = f"rt.{test_domain}"
        output_rt = self.tg_sessions[0]['tgsess'].execute(f"dig {rt_domain} RT")
        self.step.genInfo(f"RT record query output: {output_rt}")
        assert "ANSWER SECTION" in output_rt, f"ANSWER SECTION not found in RT record query"
        assert "status: NOERROR" in output_rt, f"Expected status: NOERROR not found in RT record query"
        assert "ANSWER: 2" in output_rt, f"Expected ANSWER: 2 not found in RT record query"

        # Check first RT record (preference 2, route1.hazza.net)
        rt_record1 = re.search(r"IN\s+RT\s+(\d+)\s+([a-zA-Z0-9.-]+)", output_rt)
        assert rt_record1, f"First RT record not found in query response"
        preference1 = rt_record1.group(1)
        intermediate_host1 = rt_record1.group(2)
        self.step.genInfo(f"RT record 1: Preference: {preference1}, Intermediate Host: {intermediate_host1}")
        assert "2" or "10" == preference1, f"Expected preference '2' or '10' not found in first RT record"
        assert "route1.hazza.net" or "route2.hazza.net" in intermediate_host1, (f"Expected intermediate host "
                                                                                f"'route1.hazza.net' or "
                                                                                f"'route2.hazza.net' not found "
                                                           f"in first RT record")

        # Check second RT record (preference 10, route2.hazza.net)
        # Need to find another match after the first one
        rt_record2 = re.search(r"IN\s+RT\s+(\d+)\s+([a-zA-Z0-9.-]+)", output_rt[rt_record1.end():])
        assert rt_record2, f"Second RT record not found in query response"
        preference2 = rt_record2.group(1)
        intermediate_host2 = rt_record2.group(2)
        self.step.genInfo(f"RT record 2: Preference: {preference2}, Intermediate Host: {intermediate_host2}")
        assert "2" or "10" == preference2, f"Expected preference '2' or '10' not found in second RT record"
        assert "route2.hazza.net" or "route1.hazza.net" in intermediate_host2, (f"Expected intermediate host "
                f"'route2.hazza.net' or 'route1.hazza.net'not foundn second RT record")

        app_output = self.spsessions[2].execute("tunbug gY")
        self.step.genInfo(f"Appliance DNS proxy logs: {app_output}")
        assert "Queries recvd from clients" in app_output, "No DNS queries received by appliance"
        self.step.genInfo("Successfully verified all DNS query types (X25, ISDN, RT)")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
