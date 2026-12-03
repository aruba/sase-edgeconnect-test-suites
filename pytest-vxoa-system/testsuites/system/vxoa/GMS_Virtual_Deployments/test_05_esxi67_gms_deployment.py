import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
import session


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test,
    pytest.mark.test_05_esxi67_gms_deployment
]
class Test05ESXi67GMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase):
    """
    : GMS Virtual Deployment on ESXi67.
    Description:Create VXOA on ESXi67 using ovftool.exe commands and verify and delete VM on Hypervisor.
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
        self.vm_id = None
        for entry in self.wins:
            if entry['mgmt_addr'] == self.windows_hypervisor:
                entry['windows7'] = True
                self.windows_sess = WinSession(entry)
        self.vshpere_hypervisor = self.drive_data['esxi67'][0]
        self.vmware_host = ApMgmGlobals.getTestbed().components(role='hypervisor')
        for entry in self.vmware_host:
            if entry['mgmt_addr'] == self.vshpere_hypervisor:
                self.vshpere_hypervisor_sess = session.VMware_ESXi_Shell(entry)
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.jump_host_session = self.tg_info[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["ESXI_6_7_IP_ADDR"]
        self.mac_address = self.tb_params["ESXI_6_7_MAC_ADDR"]
        self.gms_address_1 = self.tb_params["ESXI_6_7_IP_ADDR_1"]
        self.mac_address_1= self.tb_params["ESXI_6_7_MAC_ADDR_1"]
        self.session = requests.Session()
        self.tg1_fc14_ip = self.tg_info[0]['mgmt_addr']
        self.tg1_fc14_username = self.tg_info[0]['login']
        self.tg1_fc14_password = self.tg_info[0]['password']
        ########################################################
        GmsTestGlobals.GMSHOST = GmsTestGlobals.getGMSHost()
        GmsTestGlobals.GMSHOST['mgmt_addr'] = self.gms_details['mgmt_addr']
        self.modify_gms_ip_on_json(mgmt_addr=self.gms_details['mgmt_addr'])
        self.ver = os.environ['Upgrade_GMS_BRANCH']

    def test_05_esxi67_gms_deployment(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.vshpere_hypervisor)
        self.download_gms_image(self.windows_sess)
        self.create_vm_on_esxi_hypervisor_from_windows_host(self.windows_sess)
        time.sleep(150)  # wait for gms services to come up
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        self.gms_admin_and_root_password_change(self.jump_host_session)
        self.vm_sess= self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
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
        ############################################################################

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
            assert_true(int(data6['swap']['total'][:-2]) == self.swap_mem_81, "Check for swap >= 81 GB")
        else:
            assert_true(int(data6['swap']['total'][:-2]) >= self.swap_mem_64, "Check for swap >= 64 GB")

        data7 = self.verify_uuid_from_mysql(self.vm_sess)
        assert_true(data7)

        data8 = self.verify_platforms(self.vm_sess)
        assert_true(data8 == self.vmware)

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

        data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform="esxi")
        assert_true(self.operating_system_rocky_linux in data18)
        assert_true(self.operating_system_rocky_linux in data181)
        assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183) # -m support is removed 9.6.0 onwards

        data19 = self.verify_update_packges(self.vm_sess)
        assert_true("Complete!" in data19)

        # SPL-1965 - Disabled uniqueness verification until storage issue is fixed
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
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # self.upgrade_gms(self.vm_sess1)
        # gms_version = getGmsCurrentVersion()
        # self.step.genStep("GMS Version after Upgrade : %s" % gms_version)
        # assert_true(self.ver in gms_version,"gms version don't match")
        # #####################################################################

        # ==========================================
        # Disabled fips mode verification check
        # ==========================================
        # self.config_fips_mode(self.vm_sess, mode='disable')
        # self.reboot_gms(self.vm_sess)
        # time.sleep(60)
        # self.step.genStep("Creating new VM session after reboot")
        # self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # data18 = self.verify_fips_mode(self.vm_sess)
        # assert_true("0" in data18)
        # self.config_fips_mode(self.vm_sess)
        # time.sleep(60)
        # self.step.genStep("Creating new VM session after reboot")
        # self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # data19 = self.verify_fips_mode(self.vm_sess)
        # logger.info(data19)
        #assert_true("1" in data19)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.modify_gms_ip_on_json()
            self.remove_orchestrator_from_portal()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_vm_on_esxi67_hypervisor()
            self.remove_vm_on_esxi67_hypervisor(vm_name=self.vm_name_1)
            self.windows_sess.close()
            self.vshpere_hypervisor_sess.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()
            self.jump_host_session.close()


    def download_gms_image(self,jump_host_sess):
        self.step.genStep(
            "Create GMS on esxi67:%s using Windows:%s" % (self.vshpere_hypervisor, self.windows_hypervisor))
        jump_host_sess.execute("cd c:\download\orchestrator")
        jump_host_sess.execute("md %s" % self.gms_build, timeout=10)
        jump_host_sess.execute("cd %s" % self.gms_build, timeout=10)
        response = jump_host_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s-sha256.ova") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]), timeout=200)
        self.clear_buffer(jump_host_sess)
        logger.info(jump_host_sess.execute("dir"))

    def create_vm_on_esxi_hypervisor_from_windows_host(self, jump_host_sess,vm_name=None,mac_address=None):
        """create vxoa vm from esxi using CLI commands
        """
        if vm_name is None:
            vm_name = self.vm_name
        if mac_address is None:
            mac_address = self.mac_address
        self.step.genStep(
            "Create GMS on esxi67:%s using Windows:%s" % (self.vshpere_hypervisor, self.windows_hypervisor))
        time.sleep(3)
        jump_host_sess.execute("cd c:/ovftool*")
        res = jump_host_sess.execute(
            'ovftool.exe --acceptAllEulas --machineOutput --noSSLVerify --name=%s --diskMode=thick --net:"VM Network"="di-mgmt0" --datastore=datastore1 file:/c:/download/orchestrator/%s/Orchestrator-%s-sha256.ova vi://root:<set-password>@%s' % (
                vm_name, self.gms_build,self.gms_build.rsplit(".", 1)[0], self.vshpere_hypervisor), timeout=200)
        self.step.genInfo("VM Creation Output: {}".format(res))
        self.step.genStep("get vm-id")
        id = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % vm_name)
        logger.info(id)
        vm_id = re.findall(r"\d+\s+%s" % vm_name, id)
        self.vm_id = vm_id[0].split(" ")[0]
        self.step.genStep("config MAC addres of VM from ESXi hypervisor")
        out = self.vshpere_hypervisor_sess.execute(
            "./vmfs/volumes/datastore1/setMACUsedByItestScripts/setMAC.sh %s %s" % (vm_name, mac_address),
            timeout=10)
        logger.info(out)
        assert_true("successfully" in out)
        self.step.genStep("grep for mac address")
        response = self.vshpere_hypervisor_sess.execute(
            "cat /vmfs/volumes/datastore1/%s/%s.vmx | grep 'ethernet0.address '" % (vm_name, vm_name))
        assert_true(mac_address in response, "mac not configured")
        logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.vm_id))
        time.sleep(60)
        logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.on %s" % self.vm_id))
        time.sleep(60)
        power = self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.vm_id)
        assert_true("on" in power, "not powered on")
        time.sleep(80)

    def remove_vm_on_esxi67_hypervisor(self,vm_name=None):
        if vm_name is None:
            vm_name = self.vm_name
        try:
            self.step.genStep("Removing GMS VM on esxi810")
            # if self.vm_id is None:
            #     self.step.genStep("get vm-id")
            id = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % vm_name)
            logger.info(id)
            if vm_name in id:
                vm_ids = re.findall(r"\d+\s+%s" % vm_name, id)
                vm_id = vm_ids[0].split(" ")[0]
            logger.info(self.vshpere_hypervisor_sess.execute("vim-cmd vmsvc/power.off %s" % vm_id))
            time.sleep(10)
            unregister = self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/unregister %s" % vm_id)
            logger.info(unregister)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.vshpere_hypervisor_sess.execute("rm -rf /vmfs/volumes/datastore1/%s*" % vm_name)
            time.sleep(10)
            self.step.genStep("Removing ova Image")
            self.clear_buffer(self.windows_sess)
            # self.windows_sess.execute("rd /s /q c:\download\orchestrator\%s" % self.gms_build,timeout=10)
            self.windows_sess.execute("rmdir /s /q c:\download\orchestrator\%s" % self.gms_build, timeout=10)
            time.sleep(30)
            self.step.genStep("verify clean up of vm on hypervisor")
            assert_false(vm_name in self.vshpere_hypervisor_sess.execute("vim-cmd /vmsvc/getallvms | grep %s" % vm_name))


    def create_second_GMS_for_verfiy_uniquness(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1, connection_expected=False)
        time.sleep(30)
        self.create_vm_on_esxi_hypervisor_from_windows_host(self.windows_sess, vm_name=self.vm_name_1,
                                                            mac_address=self.mac_address_1)
        time.sleep(150)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1)
        self.gms_admin_and_root_password_change(self.jump_host_session, mgmt_addr=self.gms_address_1)

        self.second_gms_sess = self.login_to_VM(vm_ip=self.gms_address_1, username='admin',
                                                password=self.gms_details['password'], os_name='rockylinuxos')
