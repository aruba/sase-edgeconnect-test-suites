import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp_vrf,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verify_current_master_sends_out_vrrp_advertisement_with_priority0_when_vrrp_instance_unconfigured
]
class test_verify_current_master_sends_out_vrrp_advertisement_with_priority0_when_vrrp_instance_unconfigured(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 10
    Verify that current Master sends out the VRRP advertisement with Priority "0" when the VRRP instance is un-configured / removed
    Continue the tcpdump and delete the vrrp on ecvb, last packet should have priority 0

    06:49:23.246859 IP (tos 0x0, ttl 255, id 39168, offset 0, flags [none], proto VRRP (112), length 40)
    <redacted-ip> > <redacted-ip>: VRRPv2, Advertisement, vrid 1, prio 130, authtype simple, intvl 1s, length 20, addrs: <redacted-ip> auth "<redacted>"
06:49:24.247678 IP (tos 0x0, ttl 255, id 39424, offset 0, flags [none], proto VRRP (112), length 40)
    <redacted-ip> > <redacted-ip>: VRRPv2, Advertisement, vrid 1, prio 130, authtype simple, intvl 1s, length 20, addrs: <redacted-ip> auth "<redacted>"
06:49:24.298355 IP (tos 0x0, ttl 255, id 39680, offset 0, flags [none], proto VRRP (112), length 40)
    <redacted-ip> > <redacted-ip>: VRRPv2, Advertisement, vrid 1, prio 0, authtype simple, intvl 1s, length 20, addrs: <redacted-ip> auth "<redacted>"
    author: wwei
    """

    def init(self):
        self.filename = f"/tmp/vrrp_prio_0.txt"

    def test_verify_current_master_sends_out_vrrp_advertisement_with_priority0_when_vrrp_instance_unconfigured(self):

        self.step.genStep("Configure vrrp on ecvb,ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        self.config_vrrp('130', self.vrrp_ip, self.sps[1],advtimer=1)
        self.config_vrrp('130', self.vrrp_ip, self.sps[2],advtimer=1)
        time.sleep(60)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        content_ecvb_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        assert_equal(content_ecvb_2['mode'],"master")


        tcpdump_ecvb=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        self.step.genStep("a.IP header TTL value should be 255")
        assert_true("ttl 255" in tcpdump_ecvb)

        self.step.genStep("b.Protocol field in IP header should be 112 (VRRP)")
        assert_true("VRRP (112)" in tcpdump_ecvb)

        self.step.genStep("c.IP Source should be LAN0 address of ECVb")
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb)

        self.step.genStep("e.VRRP Protocol Version: 2")
        assert_true("VRRPv2" in tcpdump_ecvb)

        self.step.genStep("g.Virtual Router ID: 1")
        assert_true("vrid 1" in tcpdump_ecvb)

        self.step.genStep("h.Priority: 130")
        assert_true("prio 130" in tcpdump_ecvb)

        self.step.genStep("i.Auth Type: authtype simple")
        assert_true("authtype simple" in tcpdump_ecvb)

        self.step.genStep("j.Advertisement Interval: 1")
        assert_true("intvl 1s" in tcpdump_ecvb)

        self.step.genStep("k.IP address")
        assert_true(self.vrrp_ip in tcpdump_ecvb)

        self.step.genStep(lab_credentials.get('vrrp_auth'))
        assert_true(lab_credentials.get('vrrp_auth') in tcpdump_ecvb)

        self.connectAppliance()
        time.sleep(1)

        # Continue the tcpdump on ecvb
        self.tcp_spsession = ApplianceSession(self.sps[1])
        self.tcp_spsession.sendline("_spsshell")
        self.tcp_spsession.sendline("tcpdump -i lan0 -vvv > %s" % self.filename)
        time.sleep(1)  # allow tcpdump to start

        self.step.genStep("delete vrrp on ecvb")
        appliancePostBySp(RestURL.VRRP, data=[], sp=self.sps[1])
        time.sleep(5)

        # CTRL-C kills tcpdump after deleting vrrp
        self.tcp_spsession.send("\x03")

        self.step.genStep("vrrp on ecvc should become vrrp master.")
        content_ecvc_2 = applianceGetBySp(RestURL.VRRP, sp=self.sps[2])[0]
        mode_ecvc_2 = content_ecvc_2['mode']
        assert_equal(mode_ecvc_2, 'master')

        tcpdump_ecvb_2 = None
        output = self.tcp_spsession.execute("cat /tmp/vrrp_prio_0.txt")
        self.lines_from_file = [line.strip() for line in output.splitlines()]
        for line_number, line in enumerate(self.lines_from_file, start=1):
            if "prio 0" in line:
                self.step.genInfo(f"VRRP packet from ECVB with prio 0 at Line {line_number}: {line}")
                tcpdump_ecvb_2 = line
                break

        assert_true("prio 0" in tcpdump_ecvb_2, "No VRRP packet with priority 0 found in tcpdump output.")
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb_2, "Source IP does not match lan0 of ecvb.")
        assert_true("VRRPv2" in tcpdump_ecvb_2, "VRRP Protocol Version 2 not found in the packet.")
        assert_true("Advertisement" in tcpdump_ecvb_2, "Advertisement not found in the packet.")
        assert_true("vrid 1" in tcpdump_ecvb_2, "Virtual Router ID 1 not found in the packet.")
        assert_true('auth "%s"' % lab_credentials.get('vrrp_auth') in tcpdump_ecvb_2, "Authentication string '%s' not found in the packet." % lab_credentials.get('vrrp_auth'))

        prio_0_index = next((i for i, line in enumerate(self.lines_from_file) if "prio 0" in line), None)
        assert_true(prio_0_index is not None, "No line with 'prio 0' found.")

        # Loop from the "prio 0" line onwards
        vrrp_pkt_from_backup_app = None
        for line in self.lines_from_file[prio_0_index:]:
            if line.startswith((lab_credentials.get('ip_1422'))):
                self.step.genInfo(f"VRRP packet from ECVC: {line}")
                vrrp_pkt_from_backup_app = line
                break

        assert_true("prio 130" in vrrp_pkt_from_backup_app, "No VRRP packet with priority 130 found in tcpdump output.")
        assert_true((lab_credentials.get('ip_1422')) in vrrp_pkt_from_backup_app, "Source IP does not match lan0 of ecvc.")
        assert_true("VRRPv2" in vrrp_pkt_from_backup_app, "VRRP Protocol Version 2 not found in the packet.")
        assert_true("Advertisement" in vrrp_pkt_from_backup_app, "Advertisement not found in the packet.")

        self.connectAppliance()
        time.sleep(1)

    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])

            #Deployment has not configured in TC so commenting, then it will work for both vrrp with and without VRF
            #data_ecvb_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":self.ecvb_lan0,"mask":"24","subif":"","wanNexthop":"<redacted-ip>","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":self.ecvb_wan0,"mask":"24","subif":"","wanNexthop":"<redacted-ip>","wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            #appliancePostBySp("deployment", data=data_ecvb_deployment, sp=self.sps[1])

            #data_ecvc_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":self.ecvc_lan0,"mask":"24","subif":"","wanNexthop":"<redacted-ip>","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":self.ecvc_lan1,"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":self.ecvc_wan0,"mask":"24","subif":"","wanNexthop":"<redacted-ip>","wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":self.ecvc_wan1,"mask":"24","subif":"","wanNexthop":"<redacted-ip>","wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
            #appliancePostBySp("deployment", data=data_ecvc_deployment, sp=self.sps[2])

            self.tcp_spsession.execute("rm -f %s" % self.filename)
            clearAllTgInfos(self.tgs)
            self.tcp_spsession.close()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
