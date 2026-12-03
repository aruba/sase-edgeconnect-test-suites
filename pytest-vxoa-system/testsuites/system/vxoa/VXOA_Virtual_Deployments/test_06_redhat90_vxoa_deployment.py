import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_virtual_deployments_temp import SystemVxoaVirtualDeploymentsTemp


pytestmark = [
    pytest.mark.system_vxoa_virtual_deployment_test,
    pytest.mark.test_06_redhat90_vxoa_deployment
]
class test_06_redhat90_vxoa_deployment(SystemVxoaVirtualDeploymentsTemp, TestCase):
    """
    VXOA-XXXX: VXOA Virtual Deployment on Redhat.
    Description:Create VXOA on KVM using virsh commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: vasundhara

    Steps:
    1. Create VM on Redhat with name ECV.
    2. Config portal and GMS details on ECV.
    3. Approve it on GMS.
    4. send ping traffic from the TG and verfiy the flow on ECV.
    5. Remove ECV VM on Redhat hypervisor.

    """

    def setUp(self):
        self.init()
        self.redhat = ["redhat"]
        self.redhat_info = createSpecificTgInfos(tgs_name=self.redhat, params_match_rule='full')
        self.redhat_sess = self.redhat_info[0]['tgsess']
        self.redhat_info_2 = createSpecificTgInfos(tgs_name=self.redhat, params_match_rule='full')
        self.hypervisor_session = self.redhat_info_2[0]['tgsess']
        self.vxoa_details['mgmt_addr'] = self.tb_params["REDHAT_9_KVM_IP_ADDR"]
        self.vxoa_details['vxoa_mac'] = self.tb_params["REDHAT_9_KVM_MAC_ADDR"]
        self.sps[0]["mgmt_addr"]= self.tb_params["REDHAT_9_KVM_IP_ADDR"]

    def test_06_redhat90_vxoa_deployment(self):
        self.step.genStep("test to create and verify vxoa on redhat hypervisor %s" % self.redhat_info[0]['mgmt_addr'])
        self.ping_vm_ip(src_tgs_name=self.src_tg,src_tg_ip=self.tb_params["tg1-fc14-eth1"],vm_ip=self.vxoa_details['mgmt_addr'],connection_expected = False)
        self.step.genStep("check any machine up with %s by pinging, if yes abort tests" % self.vxoa_details["mgmt_addr"])
        self.create_vm_on_kvm_hypervisor(self.redhat_sess,mac_address=self.vxoa_details["vxoa_mac"])
        self.config_portal_and_gms_details_on_appliance()
        self.approve_appliace_and_verfiy_on_gms()
        self.send_ping_traffic_verify()     # Verifying traffic only on RedHat VM due to SPL-1824
        self.decommision_appliance_on_portal_and_remove_on_gms()

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.decommision_appliance_on_portal_and_remove_on_gms()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_vm_on_kvw_hypervisor(self.redhat_sess)
            self.redhat_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
