import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_nat_works_with_multicast_enabled,
    pytest.mark.datapath_branch_nat_mini
]
class TestVerifyNATWorksWithMulticastEnabled(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53398: Verify NAT with multicast enabled
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_nat_works_with_multicast_enabled(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.configMulticast(self.spsessions[0], status="enable")
        assert_true(self.verifyMulticastEnabled(self.spsessions[0], loops=40))

        self.configPimIgmp(self.spsessions[0], interface="wan0")
        time.sleep(10)
        self.configRP(self.spsessions[0], interface_ip=self.tb_para["ecvb-wan0-ip"])
        self.verifyStaticRP(self.spsessions[0])

    def after(self):
        self.configMulticast(self.spsessions[0], status="disable")

    def configMulticast(self, session, status = "enable"):
        self.step.genStep('Configure multicast %s.' % status)
        session.execute("multicast %s" % status, timeout=30)
        if status == "disable":
            running_config = [x for x in session.execute("show running-config").splitlines() if x.strip().startswith("pim") or x.strip().startswith("igmp")]
            for line in running_config:
                session.execute("no %s" % line)

    def verifyMulticastEnabled(self, session, loops=80):
        self.step.genStep('Verify multicast enabled.')
        for i in range(loops):
            output = session.execute("show pim mroute")
            if "Display data unavailable" in output:
                time.sleep(5)
            elif "Incoming Intf" in output:
                return True
            else:
                time.sleep(2)
        return False

    def configPimIgmp(self, session, interface):
        self.step.genStep('Configure PIM/IGMP on %s.' % interface)
        session.execute("pim interface %s enable" % interface)
        session.execute("igmp interface %s enable" % interface)
        time.sleep(2)

    def configRP(self, session, interface_ip):
        self.step.genStep('Configure RP with %s.' % interface_ip)
        session.execute("pim rp ip %s" % interface_ip)
        session.execute("wr m")
        time.sleep(10)
        self.step.genInfo(session.execute("show pim rp" ))

    def verifyStaticRP(self, spsession):
        find = False
        for i in range(100):
            output = self.getRPTable(spsession)
            if self.tb_para["ecvb-wan0-ip"] in output and "wan0" not in output:
                find = True
                break
            else :
                time.sleep(10)
        assert_true(find, "%s is not in rp" % self.tb_para["ecvb-wan0-ip"])

    def getRPTable(self, session):
        output = session.execute("show pim rp")
        return output