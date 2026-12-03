import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import datetime
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_ipsec_udp_change_scheme_from_gms_verify_tunnel_rebuild
]
class TestIPSecUDPChangeSchemeFromGMSVerifyTunnelRebuild(TestCase):
    """
    VXOA-50258:Change ipsec udp scheme from gms, tunnel should be rebuilt
    author: Roxanne

    1. Set up IPSec-UDP  tunnels with default setting: SHA1, Auto
    2. Create overlay and apply
    3. Verify tunnel is up
    4. Change tunnel setting: SHA-2-256, AES-256
    5. Verify the tunnel is re-created (check Up-time, tunnel ID etc.,) and status is “UP”
    bug: GMS-15462
    GMS 8.8.1 + VXOA <redacted-ip>
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.tgs_info = createSpecificTgInfos(['tga1', 'tgb1'], params_match_rule='full')
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tgb = self.tgs_info[1] # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tCli = TunnelsCli()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.mode = "ipsec_udp"

        self.step.genStep("Initialize IPSec UDP cipher suites to, auth: sha1, encrypt: auto")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i in range(1, 4):
            manager_data['settings'][str(i)]['authenticationAlgorithm'] = 'sha1'
            manager_data['settings'][str(i)]['encryptionAlgorithm'] = 'auto'
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def test_ipsec_udp_change_scheme_from_gms_verify_tunnel_rebuild(self):
        self.__createIPSecUDPTunnels()
        tunnel_id1 = self.__verifyTunnelID()
        self.__changeScheme()
        # <redacted-ip>, need 5 mins to rebuild
        self.step.genStep("wait 5 minutes")
        time.sleep(300)
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2)
        for i in range(20):
            self.tunnel_id2 = self.__verifyTunnelID()
            if tunnel_id1 == self.tunnel_id2:
                time.sleep(10)
            else:
                break

        assert_true(self.tunnel_id2 != tunnel_id1)

    def __createIPSecUDPTunnels(self):
        self.startOverlayManager()
        self.configLabelsOnSP()
        self.applyOverlay('ha', {'primary': ['1'], 'backup': []})

    def startOverlayManager(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to %s" % self.mode)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = self.mode
        manager_data['settings']['2']['mode'] = self.mode
        manager_data['settings']['3']['mode'] = self.mode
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
              'match': {"overlayAcl":"{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
              'internetPolicy': {}}
        ol_id = self.gmsrest.addOverlay(ol)
        self.gmsrest.addApplyOverlays(overlayid=ol_id)

        time.sleep(90)
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=60, interval=15)

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            #rtr3-wan0
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            sess.execute("system router %s ip %s label 1" % (route_name_wan[0], wan_ips[0]))

    def __changeScheme(self):
        self.step.genStep("Change IPSec UDP scheme, auth: sha256, encrypt: aes256")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i in range(1, 4):
            manager_data['settings'][str(i)]['authenticationAlgorithm'] = 'sha256'
            manager_data['settings'][str(i)]['encryptionAlgorithm'] = 'aes256'
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def __verifyTunnelID(self):
        #to_offshore10-ecvb_MPLS-MPLS
        tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name']
        ret = self.spsessions[0].execute("show tunnel %s" % tunnel_mpls)
        tunnelID = re.findall(r'Tunnel ID:\s+(\S+)', ret)[0]
        return tunnelID

    def tearDown(self):
        try:
            self.step.genStep("Reset tunnels.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
            self.step.genStep("Reset IPSec UDP cipher suites to, auth: sha1, encrypt: auto")
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
            for i in range(1, 4):
                manager_data['settings'][str(i)]['authenticationAlgorithm'] = 'sha1'
                manager_data['settings'][str(i)]['encryptionAlgorithm'] = 'auto'
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

