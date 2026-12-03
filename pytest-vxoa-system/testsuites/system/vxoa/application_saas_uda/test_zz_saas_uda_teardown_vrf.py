import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_zz_saas_user_define_appliacation_teardown_vrf
]
class TestVrfSanityUsecasesTeardown(SystemVxoaSaasUdaTemp, TestCase):
    """
    Clear configurations done for SaaS User define app
    author: mchavda
    """

    def test_zz_saas_user_define_appliacation_teardown_vrf(self):
        self.remove_nameserver_tg(tg=self.traffic_src1, nameserver=self.flow_dst_ip1)
        self.deleteGmsUserdefinedSaasApplication()
        self.verifyAppSync(self.sp1, find=False)
        self.verifyAppSync(self.sp2, find=False)
        self.doNotDecryptSslTraffic()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.interfaceConfig(self.sp1, interface=self.dep_interfaces[1], state=True)
        labels = ['MPLS1', 'INET1', 'INET2', 'NoLabel', 'NoLabel', 'NoLabel']
        self.update_deployment_profile(sp=self.sp1, all_update=False, label_update=True, fwmode_update=True,
                                       labels=labels)
        self.update_deployment_profile(sp=self.sp2, all_update=False, label_update=True, fwmode_update=True,
                                       labels=labels)
        self.delete_segments()
        self.delSubnets()
        self.deleteGmsUserdefinedSaasApplication()
        self.verifyAppSync(self.sp1, find=False)
        self.verifyAppSync(self.sp2, find=False)
        time.sleep(10)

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

