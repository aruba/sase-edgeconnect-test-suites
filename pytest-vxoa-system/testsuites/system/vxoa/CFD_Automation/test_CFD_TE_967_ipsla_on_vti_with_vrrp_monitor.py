import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_967_ipsla_on_vti_with_vrrp_monitor
]
class TestVerifyCFDTE967IPSLAOnVTIWithVRRPMonitor(SystemVxoaLoopbackVTITemp,SystemVxoaTemp, TestCase):
    """
    CFD_TE_967_ipsla_on_vti_with_vrrp_monitor
    author: jkumar
    steps:
        1. create the ipsec tunnel b/w ecvb and VR1
        2. create VTI on tunnel from 1.
        3. create VRRP rule show that ecvb is a master.
        4. create IPSLA rule in intf vti and to monitor vrrp on lan0 to decrease and increase.
        5. shutdown interface on which vti is created.
        5. verify the VRRP state and prio on ecvb.

    """
    def setUp(self):
        self.base_init()
        self.src_ip = self.tb_params['SP2_APPIP']
        self.dest_ip = self.drive_data['vr1_g1_ip'][0]
        self.vrrp_ip = self.tb_params['autovrf-tga-eth1']

    def test_CFD_TE_967_ipsla_on_vti_with_vrrp_monitor(self):
        self.vrs = createSpecificVRInfo(["VR1"])
        self.step.genStep("Configure VR1")
        self.config_vr1(self.vrs[0]['vr_sess'])

        self.createIpsecTunnelCLI(self.allspsessions[1], tunnel_name="vti_ipsec", s_ip=self.src_ip,
                                  d_ip=self.dest_ip, key="ecorg")
        self.step.genStep("Create vti1 using RESTAPI")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2885')), ipsec_tunnel="vti_ipsec",
                                       vti_interface="vti1")

        self.step.genStep("Check VTI interfaces on CLI and RESTAPI")
        self.verifyVTIInterface(self.allspsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2885')))
        # TBA: Above verifyVTIInterface verifies VTI interface status through CLI, need to write one for RESTAPI
        # self.conifg_vrrp()
        self.config_vrrp(118, self.vrrp_ip, self.sps[0])
        self.config_vrrp(128, self.vrrp_ip, self.sps[1])
        time.sleep(60)
        self.create_ipsla_monitor()
        time.sleep(60)
        self.allspsessions[1].execute("interface wan0 shutdown")
        time.sleep(60)
        out = self.allspsessions[1].execute("show vrrp brief")
        assert_true("backup" in out and "98" in out)
        time.sleep(60)
        self.allspsessions[1].execute("no interface wan0 shutdown")
        time.sleep(60)
        out = self.allspsessions[1].execute("show vrrp brief")
        assert_true("master" in out and "128" in out)

    def tearDown_Case(self):
        try:
            self.deleteVTIInterfaceCLI(self.allspsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.allspsessions[1], tunnel_name="vti_ipsec")
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.deleteIPSLARule(manager="MGR_vrrp-monitor_2", sp=self.sps[1])
            self.config_vrrp(120, self.vrrp_ip, self.sps[0])
            self.config_vrrp(110, self.vrrp_ip, self.sps[1])
    def create_ipsla_monitor(self):
        data = {
          "MGR_vrrp-monitor_2": {
            "operation": {
              "OPR_vrrp-monitor_3": {
                "type": "port-monitor",
                "port-name": "vti1"
              }
            },
            "upAction": {
              "UP_ACTION_vrrp-prio_5": {
                "type": "vrrp-prio",
                "port-name": "lan0",
                "inc": "30"
              }
            },
            "downAction": {
              "DN_ACTION_vrrp-prio_4": {
                "type": "vrrp-prio",
                "port-name": "lan0",
                "dec": "30"
              }
            },
            "enable": True,
            "comment": "",
            "interval": "3",
            "gms_marked": False
            }
        }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, self.sps[1])

    def deleteIPSLARule(self, manager=None, sp=None):
        self.step.genStep('Delete IPSLA rule')
        if manager is None:
            manager = self.ipsla_manager
        if sp is None:
            sp = self.sp1
        url = RestURL.IPSLA_CONFIG_MANAGERS + "/" + manager
        applianceRestDeleteBySp(url, sp)
    def config_vr1(self,vrsession):
        vr1_config = """
                    crypto isakmp key ecorg address <redacted-ip>
                    crypto isakmp keepalive 10 10 periodic
                    crypto isakmp profile ecvb
                       keyring default
                       self-identity address
                       match identity address <redacted-ip> 255.255.255.255
                    !
                    crypto ipsec transform-set strong1 esp-aes esp-sha-hmac
                     mode tunnel
                    !
                    crypto ipsec profile VTI
                     set security-association lifetime seconds 900
                     set transform-set strong1
                     set pfs group2
                     set isakmp-profile ecvb
                     responder-only
                    !
                    interface Tunnel1
                     description VTI-ecvb-wan0
                     ip address <redacted-ip> 255.255.255.0
                     tunnel source <redacted-ip>
                     tunnel mode ipsec ipv4
                     tunnel destination <redacted-ip>
                     tunnel protection ipsec profile VTI
                    !
                    ip route <redacted-ip> 255.255.255.255 <redacted-ip>
                    """

        self.step.genStep("Config being applied on VR1: \n%s" % vr1_config)
        vr1_cmds = ["terminal length 0", "conf t"]
        for line in vr1_config.splitlines():
            vr1_cmds.append(line)
        vr1_cmds.append("end")
        self.config_vr(vrsession, cmd_list=vr1_cmds)

    def config_vrrp(self,prio,vrrp_ip,sps):
        "Configure vrrp on appliance"

        data_ecv = [{"id": 0, "pkt_trace": False, "adv_timer": 1, "preempt": True, "holddown": 10, "groupId": "1",
                      "auth": lab_credentials.get('vrrp_auth'), "desc": "", "enable": "Up", "priority": prio, "vipaddr": vrrp_ip,
                      "interface": "lan0", "mode": "", "master_transitions": "", "masterip": "", "uptime": "",
                      "vipowner": False, "vmac": ""}]
        appliancePostBySp("vrrp", data_ecv, sp=sps)





