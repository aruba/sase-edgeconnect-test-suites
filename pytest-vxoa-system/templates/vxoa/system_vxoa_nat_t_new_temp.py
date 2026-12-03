import copy

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from retry import retry
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp


class SystemVxoaNewNatTTemp(SystemVxoaTemp, TestCase):
    """
    Steps of this template:
    1) Enable NAT Flag
    2) Configure NAT rule on VR
    3) Create IPSec UDP Tunnel
    4) Verify tunnel built with new discovered ip address
    5) Change NAT rule on VR
    6) Verify tunnel rebuilt with new discovered ip address
    7) Send traffic
    8) Verify flow details

    author: jkumar
    """
    def init(self):
        self.vrs_name = self.drive_data['vrs_name']
        self.tg_name = self.drive_data['tg_name']
        if self.vrs_name: self.vrs = createSpecificVRInfo(self.vrs_name)
        self.cmds = self.drive_data['cmds_a']
        self.cmds_b = self.drive_data['cmds_b']
        self.undo_cmds = self.drive_data['undo_cmds_a']
        self.undo_cmds_b = self.drive_data['undo_cmds_b']
        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps[0]['name']
        self.tunnel_mpls_b = "to_%s_MPLS1-MPLS1" % self.sps[1]['name']
        self.natted_ip = self.tb_params['rtrA-G1']
        self.natted_ip_b = self.tb_params['rtrB1-G1']
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

    def execute_cmds_on_VR(self, vr_sess, cmds=None):
        if cmds:
            logger.info(cmds)
            list(map(lambda x: vr_sess.execute(x), cmds))

    def verify_natted_ip_on_interface(self, sp, natted_ip):
        out_rest = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        for interface in out_rest["ifInfo"]:
            if interface['ifname'] == "wan0" and interface['publicIp'] == natted_ip:
                logger.info("wan0 -> %s" % natted_ip)
                return True

    def configNATIPUnderDeployment(self, natted_ip, natted_ip_b):
        self.step.genStep("Under deployment page enable NAT flag for wan0 and wan1 interfaces on appliances")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.old_rest1 = copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = natted_ip

        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, self.sps[0])

        old_rest2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.old_rest2 = copy.deepcopy(old_rest2)
        old_rest2['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = natted_ip_b

        appliancePostBySp(RestURL.DEPLOYMENT, old_rest2, self.sps[1])

    @retry(Exception, delay=10, tries=20)
    def verifyTunnelUp(self, spsession, tunnel, natted_ip):
        """
        spsession: session for appliance

        """
        try:
            logging.info("Verify tunnel %s is up with Remote IP %s." % (tunnel, natted_ip))
            state = spsession.execute("show interfaces tunnel %s summary" % tunnel)
            assert_true("Up - " in state and natted_ip in state)
        except Exception:
            raise

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])
