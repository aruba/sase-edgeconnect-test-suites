import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from retry import retry
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
import lab_credentials


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test,
    pytest.mark.test_06_xenserver_gms_deployment
]
class Test06xenserverGMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase):
    """
    : GMS Virtual Deployment on xenserver.
    Description:Create GMS on KVM using xe commands and verify and delete VM on Hypervisor.
    Supported Version: All
    author: jkumar

    Steps:
    1. Create VM on xenserver with name GMS.
    2. Config portal and account details on gms.
    3. verify the portal connection deatils.
    4. Remove GMS VM on xen hypervisor.

    """

    def setUp(self):
        self.init()
        self.xenserver = ["xenserver"]
        self.xenserver_info = createSpecificTgInfos(tgs_name=self.xenserver, params_match_rule='full')
        self.xenserver_sess = self.xenserver_info[0]['tgsess']
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.jump_host_session = self.tg_info[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["XEN_SERVER_8_1_IP_ADDR"]
        self.mac_address = self.tb_params["XEN_SERVER_8_1_MAC_ADDR"]
        self.gms_details_1['mgmt_addr'] = self.tb_params["XEN_SERVER_8_1_IP_ADDR_1"]
        self.gms_address_1 = self.tb_params["XEN_SERVER_8_1_IP_ADDR_1"]
        self.mac_address_1 = self.tb_params["XEN_SERVER_8_1_MAC_ADDR_1"]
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

    def test_06_xenserver_gms_deployment(self):
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.xenserver_info[0]['mgmt_addr'])
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'], connection_expected=False)
        self.create_gms_vm_on_xenserver_hypervisor(self.xenserver_sess)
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
        assert_true(data8 == self.xen)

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

        data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform="xen")
        assert_true(self.operating_system_rocky_linux in data18)
        assert_true(self.operating_system_rocky_linux in data181)
        assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183) # -m support is removed 9.6.0 onwards

        data19 = self.verify_update_packges(self.vm_sess)
        assert_true("Complete!" in data19)

        # SPL-1856 - Disabled uniqueness verification due to second GMS creation issue due to incorrect interface mapping
        # ##########################################################################################
        # if self.compare_gms_version(self.gms_build, "9.4.0"):
        #     self.step.genStep("create second GMS, uuid and cer and key uniqness verification")
        #     self.create_second_GMS_for_verfiy_uniquness()
        #     self.second_gms_sess = self.login_to_VM(vm_ip=self.gms_address_1, username='admin',
        #                                             password=self.gms_details['password'], os_name='rockylinuxos')
        #     if self.compare_gms_version(self.gms_build, "9.6.0"):
        #         self.wait_for_nginx_service_running(self.second_gms_sess)
        #     self.wait_for_gms_service_running(self.second_gms_sess)
        #     self.verfiy_uniquness(self.vm_sess, self.second_gms_sess)
        # else:
        #     self.step.genWarning("GMS version is not 9.4.0, so skipping the test")

        # Upgrade test disabled as we are doing test on latest build only
        # ###################################################################
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # self.config_fips_mode(self.vm_sess1, mode='disable')
        # time.sleep(60)
        # self.vm_sess1 = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
        #                                 password=self.gms_details['password'], os_name='rockylinuxos')
        # self.upgrade_gms(self.vm_sess1)
        # gms_version = getGmsCurrentVersion()
        # self.step.genStep("GMS Version after Upgrade : %s" % gms_version)
        # assert_true(self.ver in gms_version,"gms version don't match")
        # #####################################################################

    def create_gms_vm_on_xenserver_hypervisor(self,hypervisor_sess):
        """
            create vxoa vm from xenserver using CLI commands
        """
        hypervisor_sess.execute("cd /data")
        hypervisor_sess.execute("mkdir %s" % self.gms_build)
        hypervisor_sess.execute("cd %s" % self.gms_build)
        self.step.genStep("Downloading Image")
        self.step.genInfo(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s.xva") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/%s/Orchestrator-%s.xva") % (
                self.gms_build, self.gms_build.rsplit(".", 1)[0]),timeout=400)
        self.clear_buffer(hypervisor_sess)
        self.step.genStep("creating GMS VM")
        hypervisor_sess.execute("xe vm-import filename=/data/%s/Orchestrator-%s.xva force=true sr-uuid=b85df651-7ff2-9f75-9f60-f4fe17c5c906 preserve=true network-uuid=3b3baf2b-6b71-67b8-d60d-407bd912e01b mac=%s" % (self.gms_build, self.gms_build.rsplit(".", 1)[0],self.mac_address),timeout=100)
        time.sleep(100)
        vm_state = hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0])
        if "running" in vm_state:
            hypervisor_sess.execute("xe vm-shutdown vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
        vm_uuid, vif_uuids = self.get_vif_uuid(hypervisor_sess, gms="first")
        self.step.genStep("Destroying the default network as for Xenserver Hypervisor")
        for vif_uuid in vif_uuids:
            hypervisor_sess.execute("xe vif-destroy uuid=%s" % vif_uuid)
        self.step.genStep("starting GMS VM")
        hypervisor_sess.execute("xe vif-create vm-uuid=%s network-uuid=3b3baf2b-6b71-67b8-d60d-407bd912e01b mac=%s device=0" % (vm_uuid, self.mac_address), timeout=30)
        time.sleep(60)
        hypervisor_sess.execute("xe vm-start vm=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0])
        time.sleep(80)
        self.clear_buffer(hypervisor_sess)
        logger.info(hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0]))

    def create_second_gms_vm_on_xenserver_hypervisor(self,hypervisor_sess):
        """
            create vxoa vm from xenserver using CLI commands
        """
        self.step.genStep("creating GMS VM")
        hypervisor_sess.execute("xe vm-import filename=/data/%s/Orchestrator-%s.xva force=true sr-uuid=b85df651-7ff2-9f75-9f60-f4fe17c5c906 preserve=true network-uuid=3b3baf2b-6b71-67b8-d60d-407bd912e01b mac=%s" % (self.gms_build, self.gms_build.rsplit(".", 1)[0]+"2",self.mac_address),timeout=100)
        time.sleep(100)
        vm_state = hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0])
        if "running" in vm_state:
            hypervisor_sess.execute("xe vm-shutdown vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
        vm_uuid, vif_uuids = self.get_vif_uuid(hypervisor_sess, gms="second")
        self.step.genStep("Destroying the default network as for Xenserver Hypervisor")
        for vif_uuid in vif_uuids:
            hypervisor_sess.execute("xe vif-destroy uuid=%s" % vif_uuid)
        self.step.genStep("starting GMS VM")
        hypervisor_sess.execute("xe vif-create vm-uuid=%s network-uuid=3b3baf2b-6b71-67b8-d60d-407bd912e01b mac=%s device=0" % (vm_uuid, self.mac_address_1), timeout=30)
        time.sleep(60)
        hypervisor_sess.execute("xe vm-start vm=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0])
        time.sleep(80)
        self.clear_buffer(hypervisor_sess)
        logger.info(hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0]))

    @retry(Exception, delay=20, tries=10)
    def get_vif_uuid(self, hypervisor_sess, gms=None):
        try:
            self.clear_buffer(hypervisor_sess)
            if gms == "first":
                out = hypervisor_sess.execute(
                    "xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0], timeout=130)
            if gms == "second":
                out = hypervisor_sess.execute(
                    "xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0] + "_2", timeout=130)
            self.step.genInfo(out)
            self.step.genStep("Extracting vm-uuid for creating VM ")
            vm_uuid = out.split("\r\n")[0].rsplit(": ")[1]
            self.step.genInfo("vm_uuid-%s" % vm_uuid)
            self.clear_buffer(hypervisor_sess)
            time.sleep(20)
            vif_uuids = hypervisor_sess.execute("xe vif-list vm-uuid=%s" % vm_uuid, timeout=130)
            self.step.genInfo(vif_uuids)
            vif_uuid_list = [uuid.split()[-1] for uuid in vif_uuids.split("\n") if uuid.startswith("uuid")]
            self.step.genInfo("vif_uuids: {}".format(vif_uuid_list))
            self.clear_buffer(hypervisor_sess)
            return vm_uuid, vif_uuid_list
        except Exception as error:
            self.step.genInfo(error)
            raise

    def remove_gms_vm_on_xenserver_hypervisor(self,hypervisor_sess):
        try:
            self.step.genStep("Removing GMS VM on Xevserver")
            hypervisor_sess.execute("xe vm-shutdown vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
            hypervisor_sess.execute("xe vm-uninstall vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0])
            hypervisor_sess.execute("xe vm-shutdown vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0] + "2")
            hypervisor_sess.execute("xe vm-uninstall vm=Orchestrator-%s force=true" % self.gms_build.rsplit(".", 1)[0] + "2")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("removing GMS image")
            hypervisor_sess.execute("rm -rf /root/%s" % self.gms_build)
            self.clear_buffer(hypervisor_sess)
            logger.info(hypervisor_sess.execute("xe vm-list name-label=Orchestrator-%s" % self.gms_build.rsplit(".", 1)[0]))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.modify_gms_ip_on_json()
            self.remove_orchestrator_from_portal()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_gms_vm_on_xenserver_hypervisor(self.xenserver_sess)
            self.xenserver_sess.close()
            self.jump_host_session.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()

    def create_second_GMS_for_verfiy_uniquness(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1, connection_expected=False)
        time.sleep(30)
        self.create_second_gms_vm_on_xenserver_hypervisor(self.xenserver_sess)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_address_1)
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.jump_host_session, mgmt_addr=self.gms_address_1)

        self.second_gms_sess = self.login_to_VM(vm_ip=self.gms_address_1, username='admin',
                                                password=self.gms_details['password'], os_name='rockylinuxos')