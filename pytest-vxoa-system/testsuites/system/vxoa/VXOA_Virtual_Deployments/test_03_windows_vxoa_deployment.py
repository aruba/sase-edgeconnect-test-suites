import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_virtual_deployments_temp import SystemVxoaVirtualDeploymentsTemp


pytestmark = [
    pytest.mark.system_vxoa_virtual_deployment_test,
    pytest.mark.test_03_windows_vxoa_deployment
]
class Test03WindowsVxoaDeplyoment(SystemVxoaVirtualDeploymentsTemp, TestCase):
    """
    VXOA-xxxx: VXOA Virtual Deployment on Hyper-v.
    Description:Create VXOA on Hyper-v using Powershell CLI commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on windows with name ECV.
    2. Config portal and GMS details on ECV.
    3. Approve it on GMS.
    4. send ping traffic from the TG and verfiy the flow on ECV.
    5. Remove ECV VM on windows hypervisor.

    """

    def setUp(self):

        self.init()
        self.windows_hypervisor = self.drive_data['windows_hypervisor'][0]
        self.wins = ApMgmGlobals.getTestbed().components(role='wincli')
        for entry in self.wins:
            if entry['mgmt_addr'] == self.windows_hypervisor:
                self.windows_sess = WinSession(entry)
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.jump_host_session = self.tg_info[0]['tgsess']
        self.vxoa_details['mgmt_addr'] = self.tb_params["ONE_ARM_W2K22_IP_ADDR"]
        self.mac_address = self.tb_params["ONE_ARM_W2K22_MAC_ADDR"]
        self.sps[0]["mgmt_addr"] = self.tb_params["ONE_ARM_W2K22_IP_ADDR"]


    def test_03_windows_vxoa_deployment(self):
        self.step.genStep("test to create and verify vxoa on hypervisor %s" % self.windows_hypervisor)
        self.ping_vm_ip(src_tgs_name=self.src_tg,src_tg_ip=self.tb_params["tg1-fc14-eth1"],vm_ip=self.vxoa_details['mgmt_addr'],connection_expected = False)
        time.sleep(30)
        self.step.genStep("check any machine up with %s by pinging, if yes abort tests" % self.vxoa_details["mgmt_addr"])
        self.create_vm_on_hyperv_hypervisor(self.windows_sess,mac_address=self.mac_address)
        self.config_portal_and_gms_details_on_appliance()
        self.approve_appliace_and_verfiy_on_gms()
        # Not verifying traffic as Windows VM is not able to ping TG through VM due to SPL-1824, verifying traffic only on RedHat VM
        # self.send_ping_traffic_verify()
        self.decommision_appliance_on_portal_and_remove_on_gms()

    def create_vm_on_hyperv_hypervisor(self, hypervisor_sess,mac_address =None):
        hypervisor_sess.execute("cd C:\downloads")
        response = hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/latest/%s/ecv/vhd/ECV-%s.vhd ") % (
                self.vxoa_build, self.vxoa_build), timeout=600)
        assert_true("100%" in response)
        time.sleep(3)
        hypervisor_sess.execute("powershell")
        time.sleep(3)
        hypervisor_sess.execute(
            r"NEW-VM -Name %s -MemoryStartupBytes 3072MB -VHDPath 'C:\downloads\ECV-%s.vhd' -Path 'C:\Hyper-V\Virtual_Hard_Disks\' -SwitchName mgmt0-di" % (
                self.vm_name, self.vxoa_build))
        time.sleep(3)
        hypervisor_sess.execute(
            'Set-VmNetworkAdapter -VMName %s -StaticMacAddress %s' % (self.vm_name, mac_address))
        time.sleep(3)
        hypervisor_sess.execute('start-vm -Name %s' % self.vm_name)
        time.sleep(3)
        response = hypervisor_sess.execute('Get-Vm -Name %s' % self.vm_name)
        assert_true("Running" in response and "Operating normally" in response)
        time.sleep(60)

    def remove_vm_on_hyper_v_hypervisor(self, hypervisor_sess):
        hypervisor_sess.execute("powershell")
        time.sleep(60)
        hypervisor_sess.execute("stop-vm -Name %s -Force" % self.vm_name, timeout=120)
        time.sleep(10)
        hypervisor_sess.execute("remove-vm -Name %s -Force" % self.vm_name, timeout=120)
        time.sleep(10)
        hypervisor_sess.execute("Remove-Item C:\Hyper-V\Virtual_Hard_Disks\ECV\* -Force", timeout=120)
        time.sleep(10)
        hypervisor_sess.execute("Remove-Item C:\downloads\ECV-%s.vhd* -Force" % self.vxoa_build, timeout=120)
        time.sleep(30)
        self.step.genStep("verify clean up of vm on hypervisor")
        response = hypervisor_sess.execute('Get-Vm -Name %s' % self.vm_name)
        assert_false("Running" in response or "Operating normally" in response)
        hypervisor_sess.execute("exit")
        time.sleep(100)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.decommision_appliance_on_portal_and_remove_on_gms()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_vm_on_hyper_v_hypervisor(self.windows_sess)
            self.windows_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
