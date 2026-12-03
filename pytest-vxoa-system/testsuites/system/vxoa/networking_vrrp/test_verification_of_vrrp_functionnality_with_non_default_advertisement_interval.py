import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp_vrf,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verification_of_vrrp_functionnality_with_non_default_advertisement_interval
]
class test_verification_of_vrrp_functionnality_with_non_default_advertisement_interval(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 16,not finish
    Verification of VRRP functionality with non-default advertisement interval
    author: wwei
    """


    def test_verification_of_vrrp_functionnality_with_non_default_advertisement_interval(self):

        self.step.genStep("Configure vrrp on ecvb,ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        self.config_vrrp('130', self.vrrp_ip, self.sps[1],advtimer=5)
        self.config_vrrp('130', self.vrrp_ip, self.sps[2],advtimer=5)
        time.sleep(60)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        content_ecvb_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        assert_equal(content_ecvb_2['mode'],"master")


        self.step.genStep("Verify that VRRP Master sends out Gratuitous ARP to the LAN hosts to inform ")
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
        assert_true("intvl 5s" in tcpdump_ecvb)

        self.step.genStep("k.IP address")
        assert_true(self.vrrp_ip in tcpdump_ecvb)

        self.step.genStep(lab_credentials.get('vrrp_auth'))
        assert_true(lab_credentials.get('vrrp_auth') in tcpdump_ecvb)

        self.connectAppliance()
        time.sleep(1)


        self.step.genStep("From TGA and from TGB (across the tunnel), ping the VRRP IP address.")
        self.tgb['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        self.tga['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        time.sleep(5)

        tcpdump_ecvb_2=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvb_2)
        tcpdump_ecvc_2=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvc_2)


        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("Simulate VRRP Switch Over by shutting down the LAN0 interface on Master")
        self.spsessions[1].execute("interface lan0 shutdown")


        time.sleep(60)
        self.step.genStep("The mode of VRRP configured on ecvb,ecvc")
        content_ecvb=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        content_ecvc=applianceGetBySp(RestURL.VRRP,sp=self.sps[2])[0]
        mode_ecvb=content_ecvb['mode']
        mode_ecvc=content_ecvc['mode']
        assert_equal(mode_ecvb,'init')
        assert_equal(mode_ecvc,'master')

        self.step.genStep("From TGA and from TGB (across the tunnel), ping the VRRP IP address")
        self.tgb['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        self.tga['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        time.sleep(5)

        tcpdump_ecvb_3=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_false(self.vrrp_ip in tcpdump_ecvb_3)
        tcpdump_ecvc_3=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvc_3)

        self.connectAppliance()
        time.sleep(1)


    def tearDown(self):
        try:
            self.spsessions[1].execute("no interface lan0 shutdown")

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])


            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


