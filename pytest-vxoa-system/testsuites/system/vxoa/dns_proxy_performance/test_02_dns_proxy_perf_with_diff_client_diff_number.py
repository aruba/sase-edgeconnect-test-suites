import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_02_dns_proxy_perf_with_diff_client_diff_number
]
class Test02DnsProxyPerformancWithDiffClientDiffNumber(TestCase, FlowsHelpers):
    """
    Steps:
        1. Use Dnsproxy tool to send dns queries from different clients (10 clients) with different number of queries
        2. Use Dnsproxy tool to send dns queries from different clients (100 clients) with different number of queries
        3. Use Dnsproxy tool to send dns queries from different clients (256 clients) with different number of queries(10000 queries per second)
        4. Verify that no queries are lost in all the above steps

    Jira Id :-- VXOA-81159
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

    def test_02_dns_proxy_perf_with_diff_client_diff_number(self):

        self.step.genStep("Use Dnsproxy tool to send dns queries from different clients (10 clients) with different "
                          "number of queries")
        self.spsessions[2].execute("tunbug gZ")
        output = self.tg_sessions[0]['tgsess'].execute(f"dnsperf -s {self.tb_params['TG1_DPIP']} -c 10 -d "
                                                       f"first_1000_queries.txt -n "
                                                       f"10 -Q 100")
        # Regular expressions to extract the values
        queries_sent = re.search(r"Queries sent:\s+(\d+)", output)
        queries_lost = re.search(r"Queries lost:\s+(\d+)", output)
        # Extracted values as strings
        sent_value = int(queries_sent.group(1)) if queries_sent else None
        lost_value = int(queries_lost.group(1)) if queries_lost else None
        app_output = self.spsessions[2].execute("tunbug gY")
        match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
        queries_received = int(match.group(1)) if match else None
        assert_true(queries_received >= sent_value, "Queries received on appliance should be greater than or equal to queries sent from TG")
        assert_true(lost_value <= 10, "Queries lost should be close to zero")
        self.step.genInfo("Queries sent: %s, Queries received: %s, Queries lost: %s" % (sent_value, queries_received, lost_value))

        self.step.genStep("Use Dnsproxy tool to send dns queries from different clients (100 clients) with different "
                          "number of queries")
        self.spsessions[2].execute("tunbug gZ")
        output = self.tg_sessions[0]['tgsess'].execute(f"dnsperf -s {self.tb_params['TG1_DPIP']} -c 100 -d "
                                                       f"first_1000_queries.txt -n "
                                                       f"20 -Q 1000")
        # Regular expressions to extract the values
        queries_sent = re.search(r"Queries sent:\s+(\d+)", output)
        queries_lost = re.search(r"Queries lost:\s+(\d+)", output)
        # Extracted values as strings
        sent_value = int(queries_sent.group(1)) if queries_sent else None
        lost_value = int(queries_lost.group(1)) if queries_lost else None
        app_output = self.spsessions[2].execute("tunbug gY")
        match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
        queries_received = int(match.group(1)) if match else None
        assert_true(queries_received >= sent_value, "Queries received on appliance should be greater than or equal to queries sent from TG")
        assert_true(lost_value <= 10, "Queries lost should be close to zero")
        self.step.genInfo("Queries sent: %s, Queries received: %s, Queries lost: %s" % (sent_value, queries_received, lost_value))

        self.step.genStep("Use Dnsproxy tool to send dns queries from different clients (256 clients) with different "
                          "number of queries(10000 queries per second)")
        self.spsessions[2].execute("tunbug gZ")
        output = self.tg_sessions[0]['tgsess'].execute(f"dnsperf -s {self.tb_params['TG1_DPIP']} -c 256 -d "
                                                       f"first_1000_queries.txt -n "
                                                       f"100 -Q 10000")
        # Regular expressions to extract the values
        queries_sent = re.search(r"Queries sent:\s+(\d+)", output)
        queries_lost = re.search(r"Queries lost:\s+(\d+)", output)
        # Extracted values as strings
        sent_value = int(queries_sent.group(1)) if queries_sent else None
        lost_value = int(queries_lost.group(1)) if queries_lost else None
        app_output = self.spsessions[2].execute("tunbug gY")
        match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
        queries_received = int(match.group(1)) if match else None
        assert_true(queries_received >= sent_value, "Queries received on appliance should be greater than or equal to queries sent from TG")
        assert_true(lost_value <= 10, "Queries lost should be close to zero")
        self.step.genInfo("Queries sent: %s, Queries received: %s, Queries lost: %s" % (sent_value, queries_received, lost_value))

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
        list(map(lambda x: x['tgsess'].close(), self.tg_sessions))
