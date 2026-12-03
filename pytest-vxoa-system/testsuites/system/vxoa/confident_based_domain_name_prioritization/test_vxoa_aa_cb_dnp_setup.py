import pytest
"""
test_vxoa_aa_cb_dnp_setup
"""
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_aa_cb_dnp_setup
]
class test_vxoa_aa_cb_dnp_setup(SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Setup for Confidence Based Domain Name Prioritization testcases.
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
        1. Create & Apply BIO - Catchall
        2. Add Default Route via datapath IP on both TGA2 & TGC2
    """

    def test_vxoa_aa_cb_dnp_setup(self):
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[2], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")

        """ Setup for Confidence Based Domain Name Prioritization testcases."""
        self.step.genStep(
            "############################### Create & Apply BIO ##############################")
        self.createBIO()
        self.applyBIO(sps=[self.sps[0], self.sps[2]])
        self.step.genStep("#################### Add Default Route via datapath IP on both TGA2 & "
                          "TGC2 #############################")
        self.tga2_session.execute(
            "ip route add default via %s dev eth1" % self.tb_params['ECVA-LAN2'])
        self.tgc2_session.execute(
            "ip route add default via %s dev eth1" % self.tb_params['ECVC-LAN2'])

        self.step.genStep("####### Verfiying if Named Server is Running on Server TG(TGA2)")
        result1 = self.VerifySeviceActiveRunning(service="named", tg_session=self.tga2_session)
        if result1 == False:
            self.step.genInfo(" Named Service not Active & Running on SERVER TG")
            sys.exit()

        self.step.genStep("####### Verfiying if NGINX Server is Running on Server TG(TGA2)")
        result2 = self.VerifySeviceActiveRunning(service="nginx", tg_session=self.tga2_session)
        if result2 == False:
            self.step.genInfo(" Nginx Service not Active & Running on SERVER TG")
            sys.exit()
        self.step.genInfo("Both Named(BIND DNS SERVER) & NGINX (WEB SERVER) Services Active/Running on SERVER TG ")
