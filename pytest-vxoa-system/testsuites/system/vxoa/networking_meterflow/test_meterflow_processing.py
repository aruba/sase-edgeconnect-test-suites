import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.networking_meterflow,
    pytest.mark.TestMeterflowProcessing
]
class TestMeterflowProcessing(FlowsHelpers, TestCase):
    """
    vxoa-3080:Meterflow: Create TCP/UDP/ICMP flow and verify flow processing.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0]
        self.tgb = self.tgs_info[1]
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.fCli = FlowsCli()

    def verifyFlowsCounts(self, expected, src_ip, dst_ip, loops=10, interval=10, ports=['0']):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        :param expected:
        :param src_ip:
        :param dst_ip:
        :param loops:
        :param interval:
        :param ports:
        :return:
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s)." % (expected, src_ip, dst_ip))
        for i in range(loops):
            self.flows = self.fCli.getFlows(self.spsession, ports)
            self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i+1,self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False
        
    def __verifyFlowDetails(self, num):
        """
        Verify correct number of flows are displayed and the detail dialog info is correct
        num: expected number of flows
        """
        self.step.genStep('Verify %s flow(s) is displayed.' % num)
        assert_true(self.verifyFlowsCounts(num,src_ip=self.tga['datapath_ip'], dst_ip=self.tgb['datapath_ip'], ports=self.ports))
        # Verify <num> of flows are displayed
        self.step.genStep('Click on flow details, you should see route policy, qos policy and opt policy details.')
        # Open detail dialog for each flow
        # Verify the flow detail is correct
        # For Route, QoS, Optimization sections, value of "Map Name" should be "map1" and value of "Priority in Map" should be default
        for i in range(num):
            detail = self.getFlowDetailRest(val=self.ports[0])
            for policy in self.drive_data['policies']:
                key = 'General'
                if compareApplianceVersion(self.spsession, (lab_credentials.get('ip_0369') + '_84107')) and 'Optimization' == policy:
                    key = 'Optimization'
                    assert_equal(detail[key][policy][self.drive_data['map'][0]], self.drive_data['map'][1])
                    continue
                assert_equal(detail[key][policy][self.drive_data['priority'][0]], self.drive_data['priority'][1])
        
    def test_MeterflowProcessing(self):
        # Configure Route, QoS, Opt policies to use the default rule
        self.step.genStep('Go to Configuration - Route Policy, ensure only default route policy exists with priority 65535.')
        deleteRoutePolicies(self.spsession)
        
        self.step.genStep('Go to Configuration - QoS Policy, ensure only default qos policy exists with priority 65535.')
        deleteQoSPolicies(self.spsession)
        
        self.step.genStep('Go to Configuration - Optimization Policy, ensure only default optimization policy exists with priority 65535.')
        deleteOptPolicies(self.spsession)
        
        self.step.genStep('Go to Monitoring - Flows page, verify the table is empty.')
        assert_true(self.verifyFlowsCount(expected=0, ports=self.drive_data['port']))
        
        # Send traffic using iperf
        self.step.genStep('Generate tcp flow between TGs.')
        self.ports = self.drive_data['port']
        num = len(self.ports)
        self.spsession.execute('active-flows reset-all')
        time.sleep(10)
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, self.ports, protocol='tcp')
        self.__verifyFlowDetails(num)
        self.step.genStep('Ensure flow will be removed once flow ends.')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        assert_true(self.verifyFlowsCount(expected=0, ports=self.ports))
        
        self.step.genStep('Generate udp flow between TGs.')
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, self.ports, protocol='udp')
        self.__verifyFlowDetails(num)
        self.step.genStep('Ensure flow will be removed once flow ends.')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        self.spsession.execute('active-flows reset-all')
        time.sleep(10)
        assert_true(self.verifyFlowsCount(expected=0, ports=self.ports))
        
        self.step.genStep('Generate icmp flow between TGs.')
        self.ports = ["0"]
        pinging(self.tga, self.tgb)
        self.__verifyFlowDetails(num)
        self.step.genStep('Ensure flow will be removed once flow ends.')
        pingAbort(self.tga)
        time.sleep(20)
        assert_true(self.fCli.verifyFlowsCount(expected=0, spsession=self.spsession, ports=self.ports, src_ip=self.tga['datapath_ip'], dst_ip=self.tgb['datapath_ip']))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            abortSendTrafficsByIperf(self.tgb, self.tga)
            pingAbort(self.tga)
            clearAllTgInfos(self.tgs_info)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()

        
