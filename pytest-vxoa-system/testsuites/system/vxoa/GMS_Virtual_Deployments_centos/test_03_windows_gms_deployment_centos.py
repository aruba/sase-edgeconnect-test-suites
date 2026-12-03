import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test_centos,
    pytest.mark.test_03_windows_gms_deployment_centos
]
class Test03WindowsGMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase):
    """
    GMS: GMS Virtual Deployment on Hyper-v.
    Description:Create gms on Hyper-v using Powershell CLI commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on hypervisor with name GMS by downloading image from build server.
    2. Config portal and account deatils.
    3. Approve it on portal.
    4. send ping traffic from the TG to GMS and verfiy response.
    5. Verify the portal registered and gms service status to confirm proper working of image
    6. Remove GMS VM and Image on hypervisor.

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
        self.gms_details['mgmt_addr'] = self.tb_params["ONE_ARM_W2K22_IP_ADDR"]
        self.mac_address = self.tb_params["ONE_ARM_W2K22_MAC_ADDR"]

    def test_03_windows_gms_deployment(self):
        self.step.genStep("Before this test the vhdx image should be downloaded manually and placed in required path")
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.step.genStep(
            "test to create and verify gms on hypervisor %s" % self.windows_hypervisor)
        self.create_vm_on_hyperv_hypervisor(self.windows_sess)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.jump_host_session)

        self.gms_portal_config_and_approve()

        self.step.genStep("start verification suggested by Vaijayanthi")
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'])

        data1 = self.verify_gms_users(self.vm_sess)
        assert_true(self.def_usr_gms in data1 and self.def_usr_admin in data1)

        data111 = self.verify_os(self.vm_sess)
        assert_true(self.operating_system in data111)

        data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports)
        assert_true(len(data2) == 0, "Extra ports opened than expected {}".format(data2))

        data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports)
        assert_true(len(data222) == 0, "Extra ports opened than expected {}".format(data222))

        data3, data4 = self.verify_firewall(self.vm_sess)
        assert_true(self.firewall_state == data3)
        assert_true(self.firewall_services == data4)

        data5 = self.login_as_default_usr_pass(vm_ip=self.gms_details['mgmt_addr'], username='admin', password=lab_credentials.get('lab_password'))
        self.step.genInfo(self.default_usr_war in data5)

        data6 = self.verify_swap_memory(self.vm_sess)
        assert_true(int(data6['swap']['total'][:-1]) >= self.swap_mem, "Check for swap >= 64 GB")

        # data7 = self.verify_uuid_from_mysql(self.vm_sess)
        # assert_true(data7)

        data8 = self.verify_platforms(self.vm_sess)
        assert_true(data8 == self.hyperv)

        data9, data10, data101 = self.verify_db_server_stop_start(self.vm_sess)
        assert_true([True for i in data101 if self.mysql_running_msg in i])
        assert_true([True for i in data9 if self.db_stopped_msg in i])
        assert_true([True for i in data10 if self.mysql_starting_msg in i])
        assert_true([True for i in data10 if self.mysql_started_msg in i])
        assert_true([True for i in data10 if self.db_started_msg in i])

        data11 = self.verify_dot_not_in_path_var(self.vm_sess)
        assert_true("." not in data11)

        data12 = self.verify_nslookup_output(self.vm_sess)
        assert_true(self.nslookup in data12)
        data13 = self.verify_dig_output(self.vm_sess)
        assert_true(self.dig in data13)
        data14 = self.verify_whois_output(self.vm_sess)
        assert_true(self.whois in data14)

        data15 = self.verify_ulimit_output(self.vm_sess)
        assert_true(self.ulimit in data15)

        data16 = self.verify_openssl_version(self.vm_sess)
        assert_true(self.openssl_ver in data16)

        data17 = self.verify_fips_mode(self.vm_sess)
        assert_true(self.fips_mode in data17)

        # data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform='hyper-v')
        # assert_true(self.operating_system_rocky_linux in data18)
        # assert_true(self.operating_system_rocky_linux in data181)
        # assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183)

    def create_vm_on_hyperv_hypervisor(self, hypervisor_sess):
        self.step.genStep("Download the orch image manullay and place it in c:/Downloads/%s/ folder" % self.gms_build)
        hypervisor_sess.execute("md C:\downloads\%s" % self.gms_build)
        hypervisor_sess.execute("cd C:\downloads\%s" % self.gms_build)
        hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s.vhdx") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]), timeout=4200)
        time.sleep(60)
        if ("Orchestrator-%s.vhdx" % self.gms_build.rsplit(".", 1)[0]) not in hypervisor_sess.execute("dir"):
            assert_false(False, "Image not found, Download it correctly")
        time.sleep(10)
        hypervisor_sess.execute("powershell")
        time.sleep(10)
        hypervisor_sess.execute(
            r"NEW-VM -Name %s -MemoryStartupBytes 4096MB -VHDPath 'C:\downloads\%s\Orchestrator-%s.vhdx' -Path 'C:\Hyper-V\Virtual_Hard_Disks\OrchDeployTesting' -SwitchName mgmt" % (
                self.vm_name, self.gms_build,self.gms_build.rsplit(".", 1)[0]))
        time.sleep(10)
        hypervisor_sess.execute(
            'Set-VmNetworkAdapter -VMName %s -StaticMacAddress %s' % (self.vm_name, self.mac_address))
        time.sleep(10)
        hypervisor_sess.execute('start-vm -Name %s' % self.vm_name)
        time.sleep(60)
        self.clear_buffer(hypervisor_sess)
        response = hypervisor_sess.execute('Get-Vm -Name %s' % self.vm_name)
        logger.info(response)
        assert_true("Running" in response and "Operating normally" in response)
        time.sleep(180)

    def remove_vm_on_hyper_v_hypervisor(self, hypervisor_sess):
        try:
            hypervisor_sess.execute("stop-vm -Name %s -Force" % self.vm_name, timeout=320)
            time.sleep(10)
            hypervisor_sess.execute("remove-vm -Name %s -Force" % self.vm_name, timeout=260)
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("verify clean up of vm on hypervisor")
            self.clear_buffer(hypervisor_sess)
            response = hypervisor_sess.execute('Get-Vm -Name %s' % self.vm_name)
            assert_false("Running" in response or "Operating normally" in response)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.remove_orchestrator_from_portal()
            self.remove_vm_on_hyper_v_hypervisor(self.windows_sess)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.clear_buffer(self.windows_sess)
            self.windows_sess.execute("exit")
            time.sleep(30)
            logger.info(self.windows_sess.execute("rd /s /q C:\Hyper-V\Virtual_Hard_Disks\OrchDeployTesting\%s " % self.vm_name))
            self.clear_buffer(self.windows_sess)
            self.windows_sess.execute("rd /s /q C:\downloads\%s" % self.gms_build)
            self.windows_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
