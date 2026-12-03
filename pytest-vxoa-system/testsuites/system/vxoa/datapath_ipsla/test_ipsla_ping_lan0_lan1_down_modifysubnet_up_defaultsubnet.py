import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_ping_autoul,
    pytest.mark.test_ipsla_ping_lan0_lan1_down_modifysubnet_up_defaultsubnet
]
class TestIpslaPingLan0Lan1DownModifySubnetUpDefaultSubnet(TestCase):
    """
    VXOA-46884: Verify IPSLA ping changed delta value again current value
    author: ytan
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['autoul-tga1', 'autoul-tga2'], params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Generator A
        self.tga2 = self.tgs_info[1]  # Traffic Generator A2
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
        ]
        self.metric_default = 50
        self.lan0_ipsla_name = "MGR_ip-monitor_2"
        self.lan1_ipsla_name = "MGR_ip-monitor_6"
        self.metric_add0 = 25
        self.metric_add1 = 20
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def configHTTPIPSLA(self):
        json_data = {
            self.lan1_ipsla_name: {
                "mgrName": self.lan1_ipsla_name,
                "operation": {
                    "OPR_ip-monitor_7": {
                        "type": "ip-monitor",
                        "ip-monitor-ip": self.tb_para['tga2-eth1'],
                        "ka": 1,
                        "up-thresh": 3,
                        "dn-thresh": 30,
                        "port-name": "lan1",
                        "loss-dn-thresh": "0",
                        "loss-up-thresh": "0",
                        "metric-combination": "metric-or",
                        "rtt-dn-thresh": "0",
                        "rtt-up-thresh": "0",
                        "sample-int": 300
                    }
                },
                "upAction": "def-subnet",
                "downAction": {
                    "DN_ACTION_subnet-metric_8": {
                        "type": "subnet-metric",
                        "delta": "%d" % self.metric_add1
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": 30,
                "gms_marked": False
            },
            self.lan0_ipsla_name: {
                "mgrName": self.lan0_ipsla_name,
                "operation": {
                    "OPR_ip-monitor_3": {
                        "type": "ip-monitor",
                        "ip-monitor-ip": self.tb_para['tga1-eth1'],
                        "ka": 1,
                        "up-thresh": 3,
                        "dn-thresh": 30,
                        "port-name": "lan0",
                        "loss-dn-thresh": "0",
                        "loss-up-thresh": "0",
                        "metric-combination": "metric-or",
                        "rtt-dn-thresh": "0",
                        "rtt-up-thresh": "0",
                        "sample-int": 300
                    }
                },
                "upAction": "def-subnet",
                "downAction": {
                    "DN_ACTION_subnet-metric_4": {
                        "type": "subnet-metric",
                        "delta": "%d" % self.metric_add0
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": 30,
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def configureInterface(self, tgsess, status=True):
        if status:
            tgsess.execute("ip link set dev eth1 up")
        else:
            tgsess.execute("ip link set dev eth1 down")

    def getIPSLAStatus(self, ipsla_name):
        ret = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, self.sps[0])
        self.step.genInfo(ret)
        for item in ret:
            if item == ipsla_name:
                return ret[item]['curr_status_detail']

    def removeAllIPSLA(self):
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, {}, self.sps[0])

    def checkIPSLA(self, ipsla_name, status):
        for i in range(30):
            if self.getIPSLAStatus(ipsla_name) == status:
                self.step.genInfo("IPSLA %s change to %s" % (ipsla_name, status))
                return
            else:
                time.sleep(5)
        assert_true(False, "IPSLA %s is not change to %s, failed." % (ipsla_name, status))

    def systemVxoaIPSLATemp(self):
        self.removeAllIPSLA()
        self.before()
        self.configHTTPIPSLA()
        self.checkIPSLA(self.lan0_ipsla_name, "Up")
        self.checkIPSLA(self.lan1_ipsla_name, "Up")
        self.configureInterface(self.tga["tgsess"], status=False)
        self.step.genStep('First time, Verify IPSLA %s is down and subnet learned on spb add %d' % (self.lan0_ipsla_name, self.metric_add0))
        self.checkIPSLA(self.lan0_ipsla_name ,"Down")
        time.sleep(10)
        self.checkSubnetResults(75)

        self.configureInterface(self.tga2["tgsess"], status=False)
        self.step.genStep('Second time, Verify IPSLA %s is down and subnet learned on spb add %d' % (self.lan1_ipsla_name, self.metric_add1))
        self.checkIPSLA(self.lan1_ipsla_name, "Down")
        time.sleep(10)
        self.checkSubnetResults(95)

        self.configureInterface(self.tga2["tgsess"], status=True)
        self.step.genStep('Third time, Verify IPSLA %s is up and subnet learned on spb minus %d' % (self.lan1_ipsla_name, self.metric_add1))
        self.checkIPSLA(self.lan1_ipsla_name, "Up")
        time.sleep(10)
        self.checkSubnetResults(75)

        self.configureInterface(self.tga["tgsess"], status=True)
        self.step.genStep('Fourth time, Verify IPSLA %s is up and subnet learned on spb minus %d' % (self.lan0_ipsla_name, self.metric_add0))
        self.checkIPSLA(self.lan0_ipsla_name, "Up")
        time.sleep(10)
        self.checkSubnetResults(50)

    def before(self):
        #Check if there is tunnel up
        response = self.spsessions[0].execute("show tunnel summary")
        count = response.count("Up - Active")
        if count < 1:
            resetTunnel(self.spsessions, self.sps)

    def checkSubnetResults(self, metric_value):
        response = self.spsessions[1].execute("show subnet learned")
        lines = response.splitlines()
        metric = []
        for line in lines:
            if line.strip().startswith("10."):
                metric.append(line.strip().split()[1])
        self.step.genInfo("All metrics: %s" % str(metric))
        for i in range(len(metric)):
            if int(metric[i]) != metric_value:
                assert_true(False, '"modify subnet metric" does not work. it should be %d, actual value: %d' % (metric_value, int(metric[i])))
        self.step.genStep('"modify subnet metric" works well.')

    def test_ipsla_ping_lan0_lan1_down_modifysubnet_up_defaultsubnet(self):
        self.systemVxoaIPSLATemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.removeAllIPSLA()
            self.tga["tgsess"].execute("ifdown eth1; ifup eth1")
            self.tga2["tgsess"].execute("ifdown eth1; ifup eth1")
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
