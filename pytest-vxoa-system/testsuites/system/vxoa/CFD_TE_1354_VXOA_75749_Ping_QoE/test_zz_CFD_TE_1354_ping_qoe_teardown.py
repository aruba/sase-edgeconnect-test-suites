import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_app_express_te_1354_temp import AppExpressTe1354Temp


pytestmark = [
    pytest.mark.test_CFD_TE_1354_VXOA_75749_ping_qoe,
    pytest.mark.test_zz_CFD_TE_1354_ping_qoe_teardown
]
class TestZzCfdTe1354PingQoeTeardown(AppExpressTe1354Temp, TestCase):
    """
    VXOA-78840: TE-1354 CFD teardown testcase
    author: mchavda
    Steps:
    Step-1: Remove DNS Proxy config
    Step-2: Remove loopback orchestration
    Step-3: Remove ECVA as Hub site
    Step-4: Delete default subnets on ECVA and ECVB
    Step-5: Remove peer priority on ECVB and ECVC
    Step-6: Remove applied BIO and delete them
    Step-7: Remove DNS nameserver <redacted-ip> in resolve.conf in TGB1 and TGC1
    Step-8: Clean up all config in the teardown
    """

    def test_zz_CFD_TE_1354_ping_qoe_teardown(self):
        self.delete_dns_proxy(self.spb)
        self.delete_loopback_orchestration()
        self.configure_hub_site(sps=[self.spa], role=0)
        self.del_subnets(self.spa)
        self.del_subnets(self.spb)
        self.remove_peer_priority([self.spb, self.spc])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.remove_nameserver_tg(tg=self.traffic_src2, nameserver=self.dnsserversA)
        self.remove_nameserver_tg(tg=self.traffic_dst1, nameserver=self.dnsserversA)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

