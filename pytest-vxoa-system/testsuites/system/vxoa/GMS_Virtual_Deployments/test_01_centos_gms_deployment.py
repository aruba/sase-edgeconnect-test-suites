import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh, TIMEOUT
from templates.vxoa.system_gms_virtual_deployments_temp import SystemGmsVirtualDeploymentsTemp
from api.gms.login import Login
from api.gms.logout import Logout
import subprocess
import gmsCliHelper
#from useful_tools.New_upgrade_gms import get_latest_gms_image_version


pytestmark = [
    pytest.mark.system_gms_virtual_deployment_test,
    pytest.mark.test_01_centos_gms_deployment
]
class Test01CentosGMSDeplyoment(SystemGmsVirtualDeploymentsTemp, TestCase,unittest.TestCase):
    """
    : GMS Virtual Deployment on Centos.
    Description:Create GMS on KVM using virsh commands and verify and delete VM on Hypervisor.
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
        self.centos = ["centos"]
        self.centos_info = createSpecificTgInfos(tgs_name=self.centos, params_match_rule='full')
        self.centos_sess = self.centos_info[0]['tgsess']
        self.centos_info_2 = createSpecificTgInfos(tgs_name=self.centos, params_match_rule='full')
        self.hypervisor_session = self.centos_info_2[0]['tgsess']
        self.gms_details['mgmt_addr'] = self.tb_params["CENT_OS_8_5_KVM_IP_ADDR"]
        self.gms_details['gms_mac'] = self.tb_params["CENT_OS_8_5_KVM_MAC_ADDR"]
        self.gms_address_1 = self.tb_params["CENT_OS_8_5_KVM_IP_ADDR_1"]
        self.mac_address_1 = self.tb_params["CENT_OS_8_5_KVM_MAC_ADDR_1"]
        self.session = requests.Session()
        self.tg_name = ['tg1-fc14']
        self.tg_info = createSpecificTgInfos(tgs_name=self.tg_name, params_match_rule='full')
        self.tg1_fc14_ip = self.tg_info[0]['mgmt_addr']
        self.tg1_fc14_username = self.tg_info[0]['login']
        self.tg1_fc14_password = self.tg_info[0]['password']
        GmsTestGlobals.GMSHOST = GmsTestGlobals.getGMSHost()
        GmsTestGlobals.GMSHOST['mgmt_addr'] = self.gms_details['mgmt_addr']

        self.modify_gms_ip_on_json(mgmt_addr = self.gms_details['mgmt_addr'])
        self.gms_details_1['mgmt_addr'] = self.tb_params["CENT_OS_8_5_KVM_IP_ADDR_1"]
        self.gms_details_1['gms_mac'] = self.tb_params["CENT_OS_8_5_KVM_MAC_ADDR_1"]
        # self.ver = os.environ['Upgrade_GMS_BRANCH']
        # self.first_image_path = "/root/Downloads/{}/Orchestrator-{}.qcow2".format(self.gms_build,
        #                                                                           self.gms_build.rsplit(".", 1)[0])
        # self.second_image_path = "/root/Downloads/{}/{}/Orchestrator-{}.qcow2".format(self.gms_build, self.vm_name_1,
        #                                                                               self.gms_build.rsplit(".", 1)[0])


    def test_01_centos_gms_deployment(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'],connection_expected = False)
        time.sleep(30)
        self.download_gms_image_make_copies(self.centos_sess)
        self.step.genStep("test to create and verify gms on hypervisor %s" % self.centos_info[0]['mgmt_addr'])
        self.create_gms_vm_on_kvm_hypervisor(self.centos_sess)
        time.sleep(150)     # wait for gms services to come up
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details['mgmt_addr'])
        self.gms_admin_and_root_password_change(self.hypervisor_session)
        self.vm_sess = self.login_to_VM(vm_ip=self.gms_details['mgmt_addr'], username='admin',
                                        password=self.gms_details['password'], os_name='rockylinuxos')

        if self.compare_gms_version(self.gms_build, "9.6.0"):
            self.wait_for_nginx_service_running(self.vm_sess)
        self.wait_for_gms_service_running(self.vm_sess)

        self.step.genStep("start verification suggested by Vaijayanthi")
        ################################################################
        self.login_to_gms_ui_user_admin_passwd_admin_change_passwd()
        Sel().quit()
        #############################################################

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

        # Adding <redacted-ip> in resolve.conf for VM to use Google dns, this is required in qcow2 images deployment
        result = self.update_resolve_conf(self.vm_sess, os_name='rockylinuxos')
        self.step.genInfo(result)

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
        assert_true(self.default_usr_war in data5, f"Default user login warning message not found, Actual message: {data5}")

        data6 = self.verify_swap_memory(self.vm_sess)
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            assert_true(int(data6['swap']['total'][:-2]) == self.swap_mem_81, "Check for swap >= 81 GB")
        else:
            assert_true(int(data6['swap']['total'][:-2]) >= self.swap_mem_64, "Check for swap >= 64 GB")

        data7 = self.verify_uuid_from_mysql(self.vm_sess)
        assert_true(data7, "UUID verification from mysql failed, UUID found: %s" % data7)

        data8 = self.verify_platforms(self.vm_sess)
        assert_true(data8 == self.kvm, "Actual platform found: %s" % data8)

        data9, data10, data101 = self.verify_db_server_stop_start(self.vm_sess)
        assert_true([True for i in data101 if self.mysql_running_msg in i])
        assert_true([True for i in data9 if self.db_stopped_msg in i])
        assert_true([True for i in data10 if self.mysql_starting_msg in i])
        assert_true([True for i in data10 if self.mysql_started_msg in i])
        assert_true([True for i in data10 if self.db_started_msg in i])

        data11 = self.verify_dot_not_in_path_var(self.vm_sess)
        assert_true("." not in data11, "Actual PATH variable found: %s" % data11)

        data12 = self.verify_nslookup_output(self.vm_sess)
        assert_true(self.nslookup in data12, "Actual nslookup output found: %s" % data12)
        data13 = self.verify_dig_output(self.vm_sess)
        assert_true(self.dig in data13, "Actual dig output found: %s" % data13)
        data14 = self.verify_whois_output(self.vm_sess)
        assert_true(self.whois in data14, "Actual whois output found: %s" % data14)

        data15 = self.verify_ulimit_output(self.vm_sess)
        if self.compare_gms_version(self.gms_build, "9.6.0"):
            assert_true(self.ulimit_1048576 in data15,"Actual Ulimit found: %s" % data15)
        else:
            assert_true(self.ulimit_65535 in data15,"Actual Ulimit found: %s" % data15)

        data16 = self.verify_openssl_version(self.vm_sess, os_name='rockylinuxos')
        assert_true(self.openssl_ver in data16, "Actual OpenSSL version found: %s" % data16)

        data17 = self.verify_fips_mode(self.vm_sess)
        assert_true(data17, "Fips mode verification failed %s" % data17)

        data18, data181, data182, data183 = self.verify_orch_setup_options(self.vm_sess, vm_platform="kvm")
        assert_true(self.operating_system_rocky_linux in data18)
        assert_true(self.operating_system_rocky_linux in data181)
        assert_true(self.operating_system_rocky_linux in data182)
        # assert_true(self.operating_system_rocky_linux in data183) # -m support is removed 9.6.0 onwards

        data19 = self.verify_update_packges(self.vm_sess)
        assert_true("Complete!" in data19)

        #################################################################
        if self.compare_gms_version(self.gms_build, "9.4.0"):
            self.step.genStep("create second GMS, uuid and cer and key uniqness verification")
            self.create_second_GMS_for_verfiy_uniquness()
            if self.compare_gms_version(self.gms_build, "9.6.0"):
                self.wait_for_nginx_service_running(self.vm_sess)
            self.wait_for_gms_service_running(self.vm_sess)
            time.sleep(60)
            self.second_gms_sess = self.login_to_VM(vm_ip=self.gms_address_1, username='admin',
                                                    password=self.gms_details['password'], os_name='rockylinuxos')
            if self.compare_gms_version(self.gms_build, "9.6.0"):
                self.wait_for_nginx_service_running(self.second_gms_sess)
            self.wait_for_gms_service_running(self.second_gms_sess)
            self.verfiy_uniquness(self.vm_sess,self.second_gms_sess)
        else:
            self.step.genWarning("GMS version is not 9.4.0, so skipping the test")

        # Upgrade test disabled as we are doing test on latest build only
        # ####################################################################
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

    def create_second_GMS_for_verfiy_uniquness(self):
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details_1['mgmt_addr'], connection_expected=False)
        time.sleep(30)
        self.create_second_gms_vm_on_kvm_hypervisor(self.centos_sess)
        self.ping_gms(
            src_tgs_name=self.src_tg,
            src_tg_ip=self.tb_params["tg1-fc14-eth1"],
            gms_ip=self.gms_details_1['mgmt_addr'], connection_expected=True)
        time.sleep(30)
        self.gms_admin_and_root_password_change(self.hypervisor_session, mgmt_addr=self.gms_details_1['mgmt_addr'])

    def download_gms_image_make_copies(self, hypervisor_sess):
        self.step.genStep("create dir and download the {} image".format(self.gms_build))
        hypervisor_sess.execute("cd /root/Downloads")
        self.step.genStep("create dir and download the {} image".format(self.gms_build))
        hypervisor_sess.execute("mkdir {}".format(self.gms_build))
        hypervisor_sess.execute("cd {}".format(self.gms_build))
        self.step.genInfo(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
            self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        hypervisor_sess.execute(
            ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
        hypervisor_sess.execute("mkdir {}".format(self.vm_name_1))
        hypervisor_sess.execute("cd {}".format(self.vm_name_1))
        hypervisor_sess.execute("cp /root/Downloads/{}/Orchestrator-{}.qcow2 .".format(self.gms_build,
                                                                                       self.gms_build.rsplit(".", 1)[0]))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.modify_gms_ip_on_json()
            self.remove_orchestrator_from_portal()
            time.sleep(60)
            self.logout_from_VM(self.vm_sess)
            self.logout_from_VM(self.second_gms_sess)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_gms_vm_on_kvw_hypervisor(self.centos_sess)
            self.remove_secondgms_vm_on_kvw_hypervisor(self.centos_sess)
            self.centos_sess.close()
            self.hypervisor_session.close()
            self.abortTraffic(only_source=True)
            self.traffic_src_sess.close()