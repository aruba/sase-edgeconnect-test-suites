import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_virtual_deployments_temp import SystemVxoaVirtualDeploymentsTemp
import session


pytestmark = [
    pytest.mark.system_vxoa_virtual_deployment_test,
    pytest.mark.test_04_esxi7_vxoa_deployment
]
class Test04ESXi7VxoaDeplyoment(SystemVxoaVirtualDeploymentsTemp, TestCase):
    """
    VXOA-XXXX: VXOA Virtual Deployment on ESXi70.
    Description:Create VXOA on ESXi70 using ovftool commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on ESXi with name ECV.
    2. Config portal and GMS details on ECV.
    3. Approve it on GMS.
    4. send ping traffic from the TG and verfiy the flow on ECV.
    5. Remove ECV VM on ESXi hypervisor.

    """

    def setUp(self):
        self.init()
        self.windows_hypervisor = self.drive_data['windows_hypervisor'][0]
        self.vm_id = None
        self.wins = ApMgmGlobals.getTestbed().components(role='wincli')
        for entry in self.wins:
            if entry['mgmt_addr'] == self.windows_hypervisor:
                entry['windows7'] = True
                self.windows_sess = WinSession(entry)
        self.vshpere_hypervisor = self.drive_data['esxi70'][0]
        self.vmware_host = ApMgmGlobals.getTestbed().components(role='hypervisor')
        for entry in self.vmware_host:
            if entry['mgmt_addr'] == self.vshpere_hypervisor:
                self.vshpere_hypervisor_sess = session.VMware_ESXi_Shell(entry)
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.jump_host_session = self.tg_info[0]['tgsess']
        self.vxoa_details['mgmt_addr'] = self.tb_params["ESXI_7_0_IP_ADDR"]
        self.mac_address = self.tb_params["ESXI_7_0_MAC_ADDR"]
        self.session = requests.Session()
        self.tg1_fc14_ip = self.tg_info[0]['mgmt_addr']
        self.tg1_fc14_username = self.tg_info[0]['login']
        self.tg1_fc14_password = self.tg_info[0]['password']
        self.sps[0]["mgmt_addr"] = self.tb_params["ESXI_7_0_IP_ADDR"]

    def test_04_esxi7_vxoa_deployment(self):
        self.step.genStep("test to create and verify vxoa on ESXi hypervisor %s" % self.vshpere_hypervisor)
        self.ping_vm_ip(src_tgs_name=self.src_tg, src_tg_ip=self.tb_params["tg1-fc14-eth1"],
                        vm_ip=self.vxoa_details['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.create_vm_on_esxi_hypervisor_from_windows_host(self.windows_sess,mac_address=self.mac_address)
        self.config_portal_and_gms_details_on_appliance()
        self.approve_appliace_and_verfiy_on_gms()
        # Not verifying traffic as esxi7 VM is not able to ping TG through VM due to SPL-1824, verifying traffic only on RedHat VM
        # self.send_ping_traffic_verify()
        self.decommision_appliance_on_portal_and_remove_on_gms()

    def create_vm_on_esxi_hypervisor_from_windows_host(self, hypervisor_sess,mac_address =None):
        """
            create vxoa vm from esxi using CLI commands
        """
        self.step.genStep(
            "Create VXOA on ESXi70:%s using Windows:%s" % (self.vshpere_hypervisor, self.windows_hypervisor))
        hypervisor_sess.execute("cd C:\download\ova")
        response = hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/latest/%s/ecv/ova/ECV-%s.ova ") % (
                self.vxoa_build, self.vxoa_build), timeout=600)
        assert_true("100%" in response)
        time.sleep(3)
        hypervisor_sess.execute("cd c:/ovftool*")
        hypervisor_sess.execute(
            'ovftool.exe --acceptAllEulas --machineOutput --noSSLVerify --name=%s --diskMode=thick --net:"VM Network"=di-mgmt0 --datastore=datastore2 file:/C:/download/ova/ECV-%s.ova vi://root:<set-password>@%s' % (
                self.vm_name, self.vxoa_build, self.vshpere_hypervisor), timeout=200)
        self.step.genStep("get vm-id")
        id = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % self.vm_name)
        logger.info(id)
        vm_id = re.findall(r"\d+\s+%s" % self.vm_name, id)
        self.vm_id = vm_id[0].split(" ")[0]
        self.step.genStep("config MAC addres of VM from ESXi hypervisor")
        self.vshpere_hypervisor_sess.execute("cd /vmfs/volumes/datastore2/setMACUsedByItestScripts")
        out = self.vshpere_hypervisor_sess.execute(
            "./setMAC.sh %s %s" % (self.vm_name, self.mac_address),
            timeout=10)
        logger.info(out)
        assert_true("successfully" in out)
        self.step.genStep("grep for mac address")
        response = self.vshpere_hypervisor_sess.execute(
            "cat /vmfs/volumes/datastore2/%s/%s.vmx | grep 'ethernet0.address '" % (self.vm_name, self.vm_name))
        assert_true(mac_address in response, "mac not configured")
        logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.vm_id))
        time.sleep(3)
        logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.on %s" % self.vm_id))
        time.sleep(30)
        power = self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.vm_id)
        assert_true("on" in power, "not powered on")
        time.sleep(120)

    def remove_vm_on_esxi7_hypervisor(self):
        """
        Remove the VM with identifying VM id
        """
        try:
            self.step.genStep("Removing VXOA VM on ESXi70")
            if self.vm_id is None:
                self.step.genStep("get vm-id")
                id = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % self.vm_name)
                logger.info(id)
                if self.vm_name in id:
                    vm_id = re.findall(r"\d+\s+%s" % self.vm_name, id)
                    self.vm_id = vm_id[0].split(" ")[0]
            logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.off %s" % self.vm_id))
            time.sleep(10)
            unregister = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/unregister %s" % self.vm_id)
            logger.info(unregister)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.vshpere_hypervisor_sess.execute("rm -rf /vmfs/volumes/datastore2/%s*" % self.vm_name)
            time.sleep(10)
            self.step.genStep("Removing ova Image")
            self.windows_sess.execute("del C:\download\ova\ECV-%s.ova*" % self.vxoa_build)
            time.sleep(30)
            self.step.genStep("verify clean up of vm on hypervisor")
            assert_false(self.vm_name in self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % self.vm_name))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.decommision_appliance_on_portal_and_remove_on_gms()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_vm_on_esxi7_hypervisor()
            self.windows_sess.close()
            self.vshpere_hypervisor_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
