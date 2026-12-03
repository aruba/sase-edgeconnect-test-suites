import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_virtual_deployments_temp import SystemVxoaVirtualDeploymentsTemp


pytestmark = [
    pytest.mark.system_vxoa_virtual_deployment_test,
    pytest.mark.test_01_centos_vxoa_deployment
]
class Test01CentosVxoaDeplyoment(SystemVxoaVirtualDeploymentsTemp, TestCase):
    """
    VXOA-XXXX: VXOA Virtual Deployment on Centos.
    Description:Create VXOA on KVM using virsh commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on Centos with name ECV.
    2. Config portal and GMS details on ECV.
    3. Approve it on GMS.
    4. send ping traffic from the TG and verfiy the flow on ECV.
    5. Remove ECV VM on Centos hypervisor.

    """

    def setUp(self):
        self.init()
        self.centos = ["centos"]
        self.centos_info = createSpecificTgInfos(tgs_name=self.centos, params_match_rule='full')
        self.centos_sess = self.centos_info[0]['tgsess']
        self.centos_info_2 = createSpecificTgInfos(tgs_name=self.centos, params_match_rule='full')
        self.hypervisor_session = self.centos_info_2[0]['tgsess']
        self.vxoa_details['mgmt_addr'] = self.tb_params["CENT_OS_8_5_KVM_IP_ADDR"]
        self.vxoa_details['vxoa_mac'] = self.tb_params["CENT_OS_8_5_KVM_MAC_ADDR"]
        self.sps[0]["mgmt_addr"]= self.tb_params["CENT_OS_8_5_KVM_IP_ADDR"]

    def test_01_centos_vxoa_deployment(self):
        self.step.genStep("test to create and verify vxoa on centos hypervisor %s" % self.centos_info[0]['mgmt_addr'])
        self.ping_vm_ip(src_tgs_name=self.src_tg,src_tg_ip=self.tb_params["tg1-fc14-eth1"],vm_ip=self.vxoa_details['mgmt_addr'],connection_expected = False)
        self.step.genStep("check any machine up with %s by pinging, if yes abort tests" % self.vxoa_details["mgmt_addr"])
        self.create_vm_on_kvm_hypervisor(self.centos_sess,mac_address=self.vxoa_details["vxoa_mac"])
        self.config_portal_and_gms_details_on_appliance()
        self.approve_appliace_and_verfiy_on_gms()
        # Not verifying traffic as centos VM is not able to ping TG through VM due to SPL-1824, verifying traffic only on RedHat VM
        # self.send_ping_traffic_verify()
        self.decommision_appliance_on_portal_and_remove_on_gms()

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.decommision_appliance_on_portal_and_remove_on_gms()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_vm_on_kvw_hypervisor(self.centos_sess)
            self.centos_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
