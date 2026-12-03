import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_http_lan0_down_decreasevrrp_up_increasevrrp_custom_vrf
]
class TestIpslaHTTPLan0DownDecreaseVRRPUpIncreaseVRRPCustomvrf(SystemVxoaIPSLAVRFHTTPTemp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA: set monitor type= HTTP Ping, URL =www.XYZ.com , interface =lan0 , { Ka,up threshold,dn threshold ,interval} = 0/10/10/1, down action= decrease vrrp priority ,up-action=increase vrrp priority
    author: Natasha
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
        ]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tunnel_names = []

        self.url = lab_credentials.get('ipsla_host')

        self.http_request_timeout = 30
        self.interface = None
        self.keep_alive_interval = 30
        self.mark_up_after_x_succeed = 2
        self.mark_down_after_x_Failed = 1
        self.monitor_sampling_interval = 30

        self.down_action = None
        self.up_action = None
        self.comment = ""
        self.metric_default = 50



        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs_info = createSpecificTgInfos(['TGA2'],
                                              params_match_rule='full')
        self.testbed_eth0_gateway = self.drive_data['mgmt_gw'][0]

        self.tga = self.tgs_info[0]  # Traffic Generator A

        self.route_sess = self.tga[
            'tgsess']  # This configured for tga/wanem1 session which needs to configure post routing and forward
        self.init()

    def init(self):
        """

        """
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['down_action_http'][1]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action_http'][1]
        self.monitor_port = self.drive_data['monitor_port'][4]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.delta = 10
        self.default_prio = 128
        self.sess = self.spsessions[0]
        self.keep_alive_interval = 10
        self.mark_up_after_x_succeed = 10
        self.mark_down_after_x_Failed = 10
        self.monitor_sampling_interval = 10
        self.sess = self.spsessions[0]

        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])

    def before(self):
        self.configNexthopForLan(self.sps[0], eth1_ip=self.tb_para['TGA2-ETH1'], interface_name='lan2')
        self.step.genStep('Configure VRRP on appliance.')

        vrrp_cmds = ["interface lan0 vrrp 11 ip %s" % self.tb_para['VRRP_AB-IP'], "interface lan0 vrrp 11 version 2", "interface lan0 vrrp 11 admin up", "interface lan0 vrrp 11 timers advertise 1"
                     ,"interface lan0 vrrp 11 priority %s" % self.default_prio]

        for cmd in vrrp_cmds:
            self.spsessions[0].execute(cmd)
            self.spsessions[1].execute(cmd)
        self.getVRRPstatus(self.action_port)

    def configHTTPIPSLA(self):
        """
        {
          "MGR_http-monitor_2": {
            "operation": {
              "OPR_http-monitor_3": {
                "type": "http-monitor",
                "http-monitor-url": "www.google.com",
                "http-timeout": "30",
                "ka": "30",
                "up-thresh": "2",
                "dn-thresh": "3",
                "port-name": "lan0"
              }
            },
            "upAction": {
              "UP_ACTION_vrrp-prio_5": {
                "type": "vrrp-prio",
                "port-name": "lan0",
                "inc": "10"
              }
            },
            "downAction": {
              "DN_ACTION_vrrp-prio_4": {
                "type": "vrrp-prio",
                "port-name": "lan0",
                "dec": "10"
              }
            },
            "enable": true,
            "comment": "",
            "interval": "30",
            "gms_marked": false
          }
        }
        """
        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {
            self.mgr_http_monitor: {
                "mgrName": self.mgr_http_monitor,
                "operation": {
                    self.opr_http_monitor: {
                        "type": "http-monitor",
                        "http-monitor-url": self.url,
                        "http-timeout": str(self.http_request_timeout),
                        "ka": str(self.keep_alive_interval),
                        "up-thresh": self.mark_up_after_x_succeed,
                        "dn-thresh": self.mark_down_after_x_Failed,
                        "port-name": self.monitor_port
                    }
                },
                "upAction": {
                    self.up_action: {
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "inc": str(self.delta)
                    }
                },
                "downAction": {
                    self.dn_action: {
                        "type": self.drive_data['attributes_type'][3],
                        "port-name": self.action_port,
                        "dec": str(self.delta)
                    }
                },
                "enable": True,
                "comment": "",
                "interval": str(self.monitor_sampling_interval),
                "gms_marked": False
            }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)

    def checkDownResults(self):
        for i in range(30):
            down_prio = self.getVRRPstatus(self.action_port)
            # VXOA-44401: VRRP priority manipulation after an IPSLA OPER state change is wrong
            if int(down_prio) < self.default_prio:
                self.step.genInfo('The default prio is %d, then now the current prio is %s'% (self.default_prio, down_prio))
                self.step.genStep('Decrease vrrp prio works well.')
                return
            else:
                time.sleep(2)
        assert_true(False, "Decrease vrrp prio works failed.")

    def checkUpResults(self):
        for i in range(30):
            up_prio = self.getVRRPstatus(self.action_port)
            if int(up_prio) >= self.default_prio:
                self.step.genInfo('The default prio is %d, then now the current prio is %s, they are same.' % (self.default_prio, up_prio))
                self.step.genStep('VRRP prio restore.')
                return
            else:
                time.sleep(2)
        assert_true(False, "VRRP prio restore failed.")

    def tearDown_Case(self):
        self.step.genInfo("Remove vrrp on appliance")
        self.spsessions[0].execute("no interface lan0 vrrp 11")
        self.spsessions[1].execute("no interface lan0 vrrp 11")

    def test_ipsla_http_lan0_down_decreasevrrp_up_increasevrrp_custom_vrf(self):
        self.systemVxoaIPSLAVRFTemp()

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            self.deleteIPSLARule()
            self.route_sess.execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0],
                                               vrfs=["Default"], zones=["Default"])
            self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0],
                                               vrfs=["Default"], zones=["Default"])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
