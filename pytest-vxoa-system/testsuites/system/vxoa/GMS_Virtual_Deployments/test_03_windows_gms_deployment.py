import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test,
    pytest.mark.test_03_windows_gms_deployment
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
        self.session = requests.Session()
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.tg1_fc14_ip = self.tg_info[0]['mgmt_addr']
        self.tg1_fc14_username = self.tg_info[0]['login']
        self.tg1_fc14_password = self.tg_info[0]['password']
        ########################################################
        GmsTestGlobals.GMSHOST = GmsTestGlobals.getGMSHost()
        GmsTestGlobals.GMSHOST['mgmt_addr'] = self.gms_details['mgmt_addr']
        self.modify_gms_ip_on_json(mgmt_addr=self.gms_details['mgmt_addr'])
        self.ver = os.environ['Upgrade_GMS_BRANCH']
        self.mac_address = self.tb_params["ONE_ARM_W2K22_MAC_ADDR"]
        self.second_vm_name = self.vm_name_1
        self.second_mac_address= self.tb_params["ONE_ARM_W2K22_MAC_ADDR_1"]
        self.gms_address_1 = self.tb_params["ONE_ARM_W2K22_IP_ADDR_1"]
        self.second_image_folder = r'C:\downloads\%s_1' % self.gms_build
        self.second_image_path = r'C:\downloads\%s_1\Orchestrator-%s-test.vhdx' % (
            self.gms_build, self.gms_build.rsplit(".", 1)[0])
        self.first_image_path = r'C:\downloads\%s\Orchestrator-%s-test.vhdx' % (
            self.gms_build, self.gms_build.rsplit(".", 1)[0])

    def test_03_windows_gms_deployment(self):
        self.step.genStep("Before this test the vhdx image should be downloaded manually and placed in required path")
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.step.genStep(
            "test to create and verify gms on hypervisor %s" % self.windows_hypervisor)
        self.download_image_from_build_server(self.windows_sess)
        # #self.download_image_from_build_server(self.windows_sess)#for second gms
        # self.copy_image_for_second_gms(self.windows_sess)
        self.create_vm_on_hyperv_hypervisor(self.windows_sess,image_path=self.first_image_path)
        time.sleep(150)  # wait for gms services to come up
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        self.gms_admin_and_root_password_change(self.jump_host_session)
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'], os_name='rockylinuxos')

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            self.wait_for_nginx_service_running(self.vm_sess)
        self.wait_for_gms_service_running(self.vm_sess)

        self.step.genStep("start verification suggested by Vaijayanthi")
        ################################################################
        self.login_to_gms_ui_user_admin_passwd_admin_change_passwd()
        Sel().quit()
        ###############################################################
        self.tg_info1 = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.tg_session = self.tg_info1[0]['tgsess']
        self.create_gms_back_up(self.tg_session)
        self.vm_sess2 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                         password=self.gms_details['password'], os_name='rockylinuxos')
        self.gms_restore_with_gms_user(self.tg_session, self.vm_sess2)
        self.vm_sess3 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                         password=self.gms_details['password'], os_name='rockylinuxos')
        self.gms_restore_with_root_user(self.tg_session, self.vm_sess3)

        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'], os_name='rockylinuxos')
        self.gms_portal_config_and_approve(self.vm_sess)

        sc_status = self.get_sc_service_details(self.vm_sess)
        assert_true("active (running)" in sc_status)

        data1 = self.verify_gms_users(self.vm_sess)
        assert_true(self.def_usr_gms in data1 and self.def_usr_admin in data1)

        data111 = self.verify_os(self.vm_sess)
        assert_true(data111, "Host OS verification failed")

        data112 = self.verify_python_version(self.vm_sess)
        assert_true(self.python_version in data112, "Python version verification failed")

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports_9_6)
        else:
            data2 = self.verify_syslog_proxy_open_ports(self.vm_sess, self.syslog_proxy_ports)
        assert_true(len(data2) == 0, "Extra ports opened than expected {}".format(data2))

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports_9_6)
        else:
            data222 = self.verify_tcp_open_ports(self.vm_sess, self.tcp_ip_ports)
        assert_true(len(data222) == 0, "Extra ports opened than expected {}".format(data222))

        data3, data4 = self.verify_firewall(self.vm_sess)
        assert_true(self.firewall_state == data3[-1])
        assert_true(self.firewall_services == data4[-1])

        data5 = self.login_as_default_usr_pass(vm_ip=self.gms_details['mgmt_addr'], username='admin', password=lab_credentials.get('lab_password'))
        self.step.genInfo(self.default_usr_war in data5)

        data6 = self.verify_swap_memory(self.vm_sess)
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            assert_true(int(data6['swap']['total'][:-2]) >= self.swap_mem_81, "Check for swap >= 81 GB")
        else:
            assert_true(int(data6['swap']['total'][:-2]) >= self.swap_mem_64, "Check for swap >= 64 GB")

        data7 = self.verify_uuid_from_mysql(self.vm_sess)
        assert_true(data7)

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
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            assert_true(self.ulimit_1048576 in data15)
        else:
            assert_true(self.ulimit_65535 in data15)

        data16 = self.verify_openssl_version(self.vm_sess, os_name='rockylinuxos')
        assert_true(self.openssl_ver in data16)

        data17 = self.verify_fips_mode(self.vm_sess)
        assert_true(data17, "Fips mode verification failed")

        data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform="hyperv")
        assert_true(self.operating_system_rocky_linux in data18)
        assert_true(self.operating_system_rocky_linux in data181)
        assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183) # -m support is removed 9.6.0 onwards

        data19 = self.verify_update_packges(self.vm_sess)
        assert_true("Complete!" in data19)

        # SPL-1944 - Disabled uniqueness verification until storage issue is fixed
        # #################################################################
        # if self.compare_gms_version(self.gms_build, "9.4.0"):
        #     self.step.genStep("create second GMS, uuid and cer and key uniqness verification")
        #     self.create_second_GMS_for_verfiy_uniquness()
        #     self.second_gms_sess = self.login_to_VM(vm_ip=self.gms_address_1, username='admin',
        #                                             password=self.gms_details['password'], os_name='rockylinuxos')
        #     if self.compare_gms_version(self.gms_build, "9.6.0"):
        #         self.wait_for_nginx_service_running(self.second_gms_sess)
        #     self.wait_for_gms_service_running(self.second_gms_sess)
        #     self.verfiy_uniquness(self.vm_sess,self.second_gms_sess)
        # else:
        #     self.step.genWarning("GMS version is not 9.4.0, so skipping the test")

        # Upgrade test disabled as we are doing test on latest build only
        # ####################################################################
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',password=self.gms_details['password'], os_name='rockylinuxos')
        # self.config_fips_mode(self.vm_sess1, mode='disable')
        # time.sleep(60)
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',password=self.gms_details['password'], os_name='rockylinuxos')
        # self.upgrade_gms(self.vm_sess1)
        # gms_version = getGmsCurrentVersion()
        # self.step.genStep("GMS Version after Upgrade : %s" % gms_version)
        # assert_true(self.ver in gms_version,"gms version don't match")
        # #####################################################################

    def download_image_from_build_server(self, hypervisor_sess):
        self.step.genStep("Downloading GMS and place it in c:/Downloads/%s/ folder" % self.gms_build)
        hypervisor_sess.execute("md C:\downloads\%s" % self.gms_build)
        hypervisor_sess.execute("cd C:\downloads\%s" % self.gms_build)
        self.step.genStep(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s-test.vhdx") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s-test.vhdx") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]), timeout=1000)
        time.sleep(60)
    def copy_image_for_second_gms(self,hypervisor_sess):
        hypervisor_sess.execute("powershell", timeout=60)
        hypervisor_sess.execute("md %s" % self.second_image_folder)
        hypervisor_sess.execute("cd %s" % self.second_image_folder)
        hypervisor_sess.execute("Copy-Item -Path %s -Destination %s" %(self.first_image_path,self.second_image_folder),timeout=600)
        hypervisor_sess.execute('exit',timeout=320)

    def create_vm_on_hyperv_hypervisor(self, hypervisor_sess, vm_name=None, mac_address=None, image_path=None, vcpu=8):
        if vm_name is None:
            vm_name = self.vm_name
        if mac_address is None:
            mac_address = self.mac_address
        hypervisor_sess.execute("powershell",timeout=60)
        time.sleep(10)
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            hypervisor_sess.execute(
                r"NEW-VM -Name %s -MemoryStartupBytes 8192MB -VHDPath %s -Path 'C:\Hyper-V\Virtual_Hard_Disks\OrchDeployTesting' -SwitchName mgmt0-di" % (
                    vm_name, image_path), timeout=60)
            hypervisor_sess.execute('Set-VMProcessor -VMName {} -Count {}'.format(vm_name, vcpu))
        else:
            hypervisor_sess.execute(
            r"NEW-VM -Name %s -MemoryStartupBytes 4096MB -VHDPath %s -Path 'C:\Hyper-V\Virtual_Hard_Disks\OrchDeployTesting' -SwitchName mgmt0-di" % (
                vm_name, image_path),timeout=60)
        time.sleep(10)
        hypervisor_sess.execute('Set-VmNetworkAdapter -VMName %s -StaticMacAddress %s' % (vm_name, mac_address))
        time.sleep(10)
        hypervisor_sess.execute('start-vm -Name {}'.format(vm_name))
        time.sleep(60)
        self.clear_buffer(hypervisor_sess)
        response = hypervisor_sess.execute('Get-Vm -Name {}'.format(vm_name))
        logger.info(response)
        assert_true("Running" in response and "Operating normally" in response)
        self.clear_buffer(hypervisor_sess)

    def remove_vm_on_hyper_v_hypervisor(self, hypervisor_sess,vm_name=None):

        try:
            hypervisor_sess.execute("stop-vm -Name %s -Force" % vm_name, timeout=320)
            time.sleep(10)
            hypervisor_sess.execute("remove-vm -Name %s -Force" % vm_name, timeout=260)
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("verify clean up of vm on hypervisor")
            self.clear_buffer(hypervisor_sess)
            response = hypervisor_sess.execute('Get-Vm -Name %s' % vm_name)
            assert_false("Running" in response or "Operating normally" in response)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.modify_gms_ip_on_json()
            self.remove_orchestrator_from_portal()
            self.remove_vm_on_hyper_v_hypervisor(self.windows_sess,vm_name=self.vm_name)
            # self.remove_vm_on_hyper_v_hypervisor(self.windows_sess, vm_name=self.vm_name_1)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.clear_buffer(self.windows_sess)
            self.windows_sess.execute("exit")
            time.sleep(30)
            # logger.info(self.windows_sess.execute("rd /s /q C:\Hyper-V\Virtual_Hard_Disks\OrchDeployTesting\%s " % self.vm_name))
            logger.info(self.windows_sess.execute('Remove-Item "C:\Hyper-V\Virtual_Hard_Disks\OrchDeployTesting\{}" -Recurse -Force'.format(self.vm_name)))
            self.clear_buffer(self.windows_sess)
            # self.windows_sess.execute("rd /s /q C:\downloads\%s" % self.gms_build)
            # self.windows_sess.execute("rd /s /q C:\downloads\%s_1" % self.gms_build)
            self.windows_sess.execute('Remove-Item "C:\downloads\{}" -Recurse -Force'.format(self.gms_build))
            self.windows_sess.execute('Remove-Item "C:\downloads\{}_1" -Recurse -Force'.format(self.gms_build))
            self.windows_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()

    def create_second_GMS_for_verfiy_uniquness(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1, connection_expected=False)
        time.sleep(30)
        self.create_vm_on_hyperv_hypervisor(self.windows_sess,vm_name=self.second_vm_name,mac_address=self.second_mac_address,
                                            image_path=self.second_image_path)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1)
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.jump_host_session, mgmt_addr=self.gms_address_1)


