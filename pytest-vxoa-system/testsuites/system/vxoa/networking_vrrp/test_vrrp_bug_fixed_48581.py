import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import random


pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.vrrp_bug_fixed,
    pytest.mark.Test_VRRP_Bug_Fixed_48581
]
class Test_VRRP_Bug_Fixed_48581(TestCase):
    """
    VXOA-50818: Automation task for VXOA-48581: appliance VRRP configuration unexpectedly deleted
                after deployment page next hop ip modification;
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_names = ['autovls-ecvb', 'autovls-ecvc']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond_82 = compareApplianceVersion(self.spsessions[0], '8.2')
        # VRRP
        self.vrrp_ip = [(lab_credentials.get('ip_1427')), (lab_credentials.get('ip_1425'))]
        self.vrrp_init = {
            '0': [
                'interface lan0 vrrp 10 ip %s' % self.vrrp_ip[0],
                'interface lan0 vrrp 10 admin up',
                'no interface lan0 vrrp 10 debug packet-trace',
                'interface lan0 vrrp 10 description ""',
                'interface lan0 vrrp 10 preempt',
                'interface lan0 vrrp 10 priority 130',
                'interface lan0 vrrp 10 timers advertise 1',
                'interface lan0 vrrp 10 timers holddown 10',
                'wr m'
            ],
            '1': [
                'interface lan0 vrrp 10 ip %s' % self.vrrp_ip[0],
                'interface lan0 vrrp 10 admin up',
                'no interface lan0 vrrp 10 debug packet-trace',
                'interface lan0 vrrp 10 description ""',
                'interface lan0 vrrp 10 preempt',
                'interface lan0 vrrp 10 priority 128',
                'interface lan0 vrrp 10 timers advertise 1',
                'interface lan0 vrrp 10 timers holddown 10',
                'wr m'
            ]
        }
        # neId
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.sp_neid = [b_ne, c_ne]
        # Default Deployment
        self.deployment_init_b = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0])
        self.deployment_init_c = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1])

    def removeHA(self):
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0], self.deployment_init_b)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1], self.deployment_init_c)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.sp_neid[0],
                           {"overlaySettings": {"ipsecUdpPort": ""}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.sp_neid[1],
                           {"overlaySettings": {"ipsecUdpPort": ""}})
        postGmsRestSession(GmsRestURL.HAGROUPS, {})
        time.sleep(20)

    def configureHA(self):
        ha_data = getGmsRestSession(GmsRestURL.HAGROUPS)
        if len(ha_data) > 0:
            self.removeHA()
        else:
            self.step.genStep('Configure HA between ecvb and ecvc on wan2')

            postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.sp_neid[0],
                               {"overlaySettings": {"ipsecUdpPort": "10003"}})
            postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.sp_neid[1],
                               {"overlaySettings": {"ipsecUdpPort": "10004"}})

            b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0])
            c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1])
            for num, mode_ifs in enumerate(b_deployment['modeIfs']):
                if mode_ifs['ifName'] == 'lan0':
                    b_deployment['modeIfs'][num]['applianceIPs'][0]['wanNexthop'] = self.vrrp_ip[0]
                    break
            for num, mode_ifs in enumerate(c_deployment['modeIfs']):
                if mode_ifs['ifName'] == 'lan0':
                    c_deployment['modeIfs'][num]['applianceIPs'][0]['wanNexthop'] = self.vrrp_ip[0]
                    break
            b_deployment['sysConfig']['haIf'] = 'wan2'
            c_deployment['sysConfig']['haIf'] = 'wan2'
            b_deployment['modeIfs'].append({
                "devNum": "rtr3",
                "ifName": "wan2",
                "applianceIPs": [
                    {
                        "ip": (lab_credentials.get('ip_2854')),
                        "mask": 30,
                        "wanNexthop": (lab_credentials.get('ip_2855')),
                        "dhcp": False,
                        "lanSide": False,
                        "wanSide": True,
                        "label": "2",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {
                            "outbound": "4000"
                        },
                        "haif": True,
                        "zone": 0,
                        "vlan": 100
                    },
                    {
                        "ip": (lab_credentials.get('ip_2857')),
                        "mask": 30,
                        "wanNexthop": (lab_credentials.get('ip_2858')),
                        "dhcp": False,
                        "lanSide": False,
                        "wanSide": True,
                        "label": "",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {
                            "outbound": "4000"
                        },
                        "haif": True,
                        "zone": 0,
                        "vlan": 101
                    }
                ],
                "side": "wan"
            })
            b_deployment['modeIfs'].append({
                "devNum": "rtr4",
                "ifName": "wan2",
                "applianceIPs": [
                    {
                        "ip": (lab_credentials.get('ip_2861')),
                        "mask": 30,
                        "wanNexthop": "",
                        "dhcp": False,
                        "lanSide": True,
                        "wanSide": False,
                        "label": "",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {},
                        "haif": True,
                        "zone": 0,
                        "vlan": 102
                    }
                ],
                "side": "lan"
            })
            c_deployment['modeIfs'].append({
                "devNum": "rtr5",
                "ifName": "wan2",
                "applianceIPs": [
                    {
                        "ip": (lab_credentials.get('ip_2855')),
                        "mask": 30,
                        "wanNexthop": "",
                        "dhcp": False,
                        "lanSide": True,
                        "wanSide": False,
                        "label": "",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {},
                        "haif": True,
                        "zone": 0,
                        "vlan": 100
                    },
                    {
                        "ip": (lab_credentials.get('ip_2858')),
                        "mask": 30,
                        "wanNexthop": "",
                        "dhcp": False,
                        "lanSide": True,
                        "wanSide": False,
                        "label": "",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {},
                        "haif": True,
                        "zone": 0,
                        "vlan": 101
                    }
                ],
                "side": "lan"
            })
            c_deployment['modeIfs'].append({
                "devNum": "rtr6",
                "ifName": "wan2",
                "applianceIPs": [
                    {
                        "ip": (lab_credentials.get('ip_2860')),
                        "mask": 30,
                        "wanNexthop": (lab_credentials.get('ip_2861')),
                        "dhcp": False,
                        "lanSide": False,
                        "wanSide": True,
                        "label": "1",
                        "harden": 0,
                        "behindNAT": "none",
                        "maxBW": {
                            "outbound": "4000"
                        },
                        "haif": True,
                        "zone": 0,
                        "vlan": 102
                    }
                ],
                "side": "wan"
            })
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0], b_deployment)
            postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1], c_deployment)
            postGmsRestSession(GmsRestURL.HAGROUPS, {
                "0": {
                    "appliances": [
                        {
                            #"nePk": "1.NE",
                            "nePk": self.sp_neid[0],
                            "haIf": "wan2",
                                    "haSyncInfo": {
                                      "haSyncInterface": "wan2.164",
                                      "localIP": (lab_credentials.get('ip_2866')),
                                      "peerIP": (lab_credentials.get('ip_2867'))
                                    }
                        },
                        {
                            #"nePk": "2.NE",
                            "nePk": self.sp_neid[1],
                            "haIf": "wan2",
                                    "haSyncInfo": {
                                      "haSyncInterface": "wan2.164",
                                      "localIP": (lab_credentials.get('ip_2867')),
                                      "peerIP": (lab_credentials.get('ip_2866'))
                                    }
                        }
                    ],
                    "subnet": (lab_credentials.get('ip_2853') + "/24"),
                    "mask": 30,
                    "vlanStart": 100
                }
            })
            time.sleep(20)

    def modifyHA(self):
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0])
        for num, mode_ifs in enumerate(b_deployment['modeIfs']):
            if mode_ifs['ifName'] == 'lan0':
                b_deployment['modeIfs'][num]['applianceIPs'][0]['wanNexthop'] = self.vrrp_ip[1]
                break
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1])
        for num, mode_ifs in enumerate(c_deployment['modeIfs']):
            if mode_ifs['ifName'] == 'lan0':
                c_deployment['modeIfs'][num]['applianceIPs'][0]['wanNexthop'] = self.vrrp_ip[1]
                break
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0], b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1], c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {
                "appliances": [
                    {
                        # "nePk": "1.NE",
                        "nePk": self.sp_neid[0],
                        "haIf": "wan2",
                                "haSyncInfo": {
                                  "haSyncInterface": "wan2.164",
                                  "localIP": (lab_credentials.get('ip_2866')),
                                  "peerIP": (lab_credentials.get('ip_2867'))
                                }
                    },
                    {
                        # "nePk": "2.NE",
                        "nePk": self.sp_neid[1],
                        "haIf": "wan2",
                                "haSyncInfo": {
                                  "haSyncInterface": "wan2.164",
                                  "localIP": (lab_credentials.get('ip_2867')),
                                  "peerIP": (lab_credentials.get('ip_2866'))
                                }
                    }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100
            }
        })
        time.sleep(20)

    def configVRRP(self):
        for sp, name in enumerate(self.sp_names):
            self.step.genStep('Remove all existing VRRP by CLI on %s.' % name)
            output = self.spsessions[sp].execute('show vrrp brief')
            lines = output.split("\r\n")
            lines_count = len(lines)
            for j in range(lines_count):
                row = lines[j].strip().split()
                if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                    self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))
            self.step.genStep('Add VRRP by CLI on %s.' % name)
            list(map(lambda x: self.spsessions[sp].execute(x), self.vrrp_init[str(sp)]))

    def verifyVRRP(self):
        for sp, name in enumerate(self.sp_names):
            self.step.genStep('Verify VRRP for appliance %s from Orchestrator' % name)
            vrrp_data = getGmsRestSession(GmsRestURL.GMS_VRRP_NEPK % (self.sp_neid[sp], 'false'))
            self.step.genInfo('vrrp_data: %s' % vrrp_data)
            assert_true(len(vrrp_data) >= 1)
            assert_true(str(vrrp_data[0]['vipaddr']) == str(self.vrrp_ip[0]))

    def verifyLanSideIpAddress(self, exp_idx=1):
        self.step.genStep("Expected lan side next hop ip address updated to be: %s" % self.vrrp_ip[int(exp_idx)])
        deployment_b = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[0])
        for num, mode_ifs in enumerate(deployment_b['modeIfs']):
            if mode_ifs['ifName'] == 'lan0':
                lan_nh_b = deployment_b['modeIfs'][num]['applianceIPs'][0]['wanNexthop']
                break
        deployment_c = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_neid[1])
        for num, mode_ifs in enumerate(deployment_c['modeIfs']):
            if mode_ifs['ifName'] == 'lan0':
                lan_nh_c = deployment_c['modeIfs'][num]['applianceIPs'][0]['wanNexthop']
                break
        self.step.genStep("Updated lan side ip address, lan_nh_b: %s, lan_nh_c: %s" % (lan_nh_b, lan_nh_c))
        assert_true(str(lan_nh_b) == self.vrrp_ip[int(exp_idx)])
        assert_true(str(lan_nh_c) == self.vrrp_ip[int(exp_idx)])

    def test_VRRP_Bug_Fixed_48581(self):
        if not self.beyond_82:
            self.step.genStep(("The VXOA-48581 only affect " + lab_credentials.get('ip_0367') + "+"))
        else:
            self.step.genStep("Configure VRRP")
            self.configVRRP()

            self.step.genStep("Configure HA on Appliance, with the lan side next hop IP address updated.")
            self.configureHA()

            self.step.genStep("Verify VRRP information from Orchestrator. All the information is rightly displayed.")
            self.verifyVRRP()

            self.step.genStep("Change the LAN side next hop ip address to be: %s" % self.vrrp_ip[1])
            self.modifyHA()

            self.step.genStep("Verify the lan side next hop ip address updated.")
            self.verifyLanSideIpAddress()

            self.step.genStep(("On VXOA " + lab_credentials.get('ip_0358') + "_74197, VRRP information from Orchestrator is blank."))
            self.step.genStep("On VXOA 8.2.0.0.76457 (Fixed), VRRP is populated with the right information.")
            self.verifyVRRP()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            if self.beyond_82:
                self.step.genStep('Remove HA and restore Deployment.')
                self.removeHA()

                self.step.genStep('Restore VRRP.')
                self.configVRRP()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
