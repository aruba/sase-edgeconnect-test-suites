import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import datetime
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_tunnels_remote_ip_not_none
]
class TestIPV6TunnelRemoteIPShouldNotNone(SystemVxoaDataIPv6Temp, TestCase):
    """
    VXOA-50021:IPv6 Tunnel Remote ip should not be None
    author: Roxanne

    1. Configure IPv6 address for WAN interface
    2. Create BIO with IPSEC-UDP tunnel in Tunnel setting
    3. Apply BIO on Appliances
    4. Check IPv6 underlay Tunnel details
    5. Make sure that "Remote IP : Port" column is not NONE <<< This was problem
    6. It should show Remote IP and port in "Remote IP : Port" column as below

    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.mode = "ipsec_udp"
        self.port = 12000

        self.sps_name = ['vxa1', 'vxc1']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()

        self.wan_labels = self.gmsrest.getWANLabels()

    def test_ipv6_tunnels_remote_ip_not_none(self):
        self.__createIPSecUDPTunnels()
        self.__checkRemoteIP()

    def __createIPSecUDPTunnels(self):
        self.configLabelsOnSP()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1'], 'backup': []})

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        self.spsessions[0].execute("system router rtr1 ip %s label %s" % (self.tb_params['vxa1-wan0-ip'], self.wan_labels[self.drive_data['wan_labels'][0]]))
        self.spsessions[1].execute(
            "system router rtr3 ip %s label %s" % (self.tb_params['vxc1-wan0-ip'], self.wan_labels[self.drive_data['wan_labels'][0]]))

    def startOverlayManager(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == None:
            self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i in manager_data['settings']:
            manager_data['settings'][i]['mode'] = "ipsec_udp"
        # manager_data['settings']['1']['mode'] = "ipsec_udp"
        # manager_data['settings']['2']['mode'] = "ipsec_udp"
        # manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def applyOverlay(self, bonding_policy, wan_ports={'primary':['1'], 'backup': []}):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep('Configure IPSec UDP Tunnel between SP1 and SP2')
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        ol = {'name': "ipsec_udp_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {"overlayAcl":"{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gmsrest.addOverlay(ol)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['sk-vxa1', 'sk-vxc1']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)

        time.sleep(90)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

    def __checkRemoteIP(self):
        self.step.genStep("Check 'Remote IP : Port' column is not NONE")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a1_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
        c1_ne = [x for x in appliances if x['hostName'].endswith('c1')][0]['id']

        self.step.genInfo("Check 'Remote IP : Port' column is not NONE in appliance: %s" % self.sps_name[0])
        for i in range(5):
            ret = getGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS % a1_ne)
            if ret != {}:
                actual_dest = ret[list(ret.keys())[0]]["destIpAddress"]
                actual_port = ret[list(ret.keys())[0]]["ipsecUdpDport"]
                self.step.genInfo("Remote IP: expected: %s, actual: %s" % (self.tb_params['vxc1-wan0-ip'], actual_dest))
                self.step.genInfo("Port: expected: %s, actual: %s" % (self.port, actual_port))
                assert_true(actual_dest == self.tb_params['vxc1-wan0-ip'])
                assert_true(actual_port == self.port)
                break
            else:
                time.sleep(5)

        self.step.genInfo("Check 'Remote IP : Port' column is not NONE in appliance: %s" % self.sps_name[1])
        for i in range(5):
            ret = getGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS % c1_ne)
            if ret !={}:
                actual_dest = ret[list(ret.keys())[0]]["destIpAddress"]
                actual_port = ret[list(ret.keys())[0]]["ipsecUdpDport"]
                self.step.genInfo("Remote IP: expected: %s, actual: %s" % (self.tb_params['vxa1-wan0-ip'], actual_dest))
                self.step.genInfo("Port: expected: %s, actual: %s" % (self.port, actual_port))
                assert_true(actual_dest == self.tb_params['vxa1-wan0-ip'])
                assert_true(actual_port == self.port)
                break
            else:
                time.sleep(5)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def tearDown(self):
        try:
            self.step.genStep("Reset tunnels.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.restoreLabels()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

