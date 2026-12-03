import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from api.common.traffic_common_lib import *
import gmsCliHelper
from retry import retry
import itertools
import os
import re
import base64
import time
import datetime

class system_vxoa_pki_phase2_temp(unittest.TestCase):
    """
    Library for PKI phase2
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tg_names = self.get_tgs(self.tb_components)
        self.gms_ip = next(self.tb_components[i]['mgmt_addr']
                           for i in self.tb_components if self.tb_components[i]['role'] == "gmscli")
        # self.gms_user = next(self.tb_components[i]['login']
        #                             for i in self.tb_components if self.tb_components[i]['role'] == "gmscli")
        self.gms_pwd = next(self.tb_components[i]['root_password']
                             for i in self.tb_components if self.tb_components[i]['role'] == "gmscli")
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        # self.tg_ses = []
        # for tg in self.tgs_info:
        #     self.tg_ses.append(tg['tgsess'])
        self.nepk_list = self.getAllApplianceID(self.sps)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.tun_cli = TunnelsCli()
        self.flowscli = FlowsCli()
        self.traffic = TrafficTest()
        self.is_944 = self.check_ecv_version(self.spsessions[0], '9.4.4')
        self.sp0_wan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan0", cli_type='spcli')
        self.sp1_wan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        self.sp0_wan1_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan1", cli_type='spcli')
        self.sp1_wan1_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan1", cli_type='spcli')
        self.wan_ips = [self.sp0_wan0_ip, self.sp1_wan0_ip]
        self.est_ip = self.tgs_info[0]['mgmt_addr']
        self.est_server = self.tgs_info[0]['tgsess']
        self.client = self.tgs_info[0]['tgsess']
        self.server = self.tgs_info[2]['tgsess']
        self.client_ip = self.getIntfIP(sess=self.client, intf="eth1", cli_type='tg')
        self.server_ip = self.getIntfIP(sess=self.server, intf="eth1", cli_type='tg')
        self.est_server_path = self.drive_data['est_server_path'][0]
        self.est_ca_path = self.drive_data['est_ca_path'][0]
        self.run_est_cmd = self.drive_data['run_est'][0]
        self.create_estCA_cmd = self.drive_data['create_est_ca'][0]
        self.estCA_cert = self.drive_data['est_ca_cert'][0]
        self.est_port = self.drive_data['port'][0]
        self.est_username = self.drive_data['credentials'][0]
        self.est_pwd = self.drive_data['credentials'][1]
        self.est_hostname = self.drive_data["est_hostname"][0]
        self.est_server_name = self.drive_data["est_server_name"][0]
        self.def_est_profile = "SQAAUTO16_setup"
        self.estCA_alias = "sqaauto16est"
        self.default_est_cn = []
        for sp in self.sps:
            self.default_est_cn.append(sp['name']+"@example.com")
        self.ca_dir_names = "CA_Setup"
        self.ca_certs = self.drive_data["ca_certs"]
        self.csr_dir = self.drive_data["csr_dir"]
        self.appliance_cn = self.drive_data["app_cn"]
        self.ca_cn = "SQA_AUTO16_Automation_rootCN"
        self.default_cn = ["ecva_auto_cn22", "ecvb_auto_cn2"]
        self.default_labels = ["ecva_auto_test2", "ecvb_auto_test2"]
        self.gms_label = "orch_sqa"
        self.gms_cn = "sqaauto16_gms_cn"
        self.san = self.drive_data["san"][0]
        self.conf_files = self.drive_data['conf_files']
        self.validation_conf = self.drive_data['validation_conf'][0]
        self.root_validation_conf = self.drive_data['validation_conf'][1]
        self.ocsp_ports = ["8080", "8090"]
        self.root_ocsp_url = self.drive_data['root_ocsp'][0]
        self.int_ocsp_url = self.drive_data['int_ocsp'][0]
        self.init()

    def getAllApplianceID(self, sps):

        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list

    def getIntfIP(self, sess, intf, cli_type='spcli'):
        self.step.genInfo("Get %s interface IP" % intf)
        if cli_type == "spcli":
            intf_detail = sess.execute('show interface %s brief' % intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)', intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask', intf_detail).group(1)
        return intf_ip

    def rebootAppliance(self, sp):
        value = [self.sps.index(x) for x in self.sps if x['name'] == sp.hostname]
        sp.execute('wr m')
        sp.execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([sp])
        self.step.genStep("Wait 45 seconds to reboot ")
        time.sleep(45)
        self.step.genStep("Regain appliance  session")
        sp.close()
        self.spsessions[value[0]] = ApplianceSession(self.sps[value[0]])


    def add_del_custom_ca_trust_store(self, alias, key):
        self.step.genStep("GET ID of the alias")
        response = getGmsRestSession(GmsRestURL.ADD_CUSTOM_CA_CERT_STORE)
        id= [ca['id'] for ca in response if ca['alias'] == alias]
        if len(id) > 0:
            self.step.genInfo("Deleting old EST CA certificate \"{}\" from custom trust store".format(alias))
            deleteGmsRestSession(GmsRestURL.DEL_CUSTOM_CA_CERT_STORE % (str(id[0])))
            self.restart_gms_service()
        data = {"alias": alias, "key": key}
        self.step.genInfo("Adding new EST CA certificate in Custom CA trust store: \nAdd data: {}".format(data))
        postGmsRestSession(GmsRestURL.ADD_CUSTOM_CA_CERT_STORE, data)

    def verify_custom_ca_turst_store(self, aliases):
        """
        To verify the certificate is uploaded in custom CA trust store-GMS
        """
        self.step.genInfo("Verify certs {} are present in custom CA trust store".format(aliases))
        response = getGmsRestSession(GmsRestURL.ADD_CUSTOM_CA_CERT_STORE)
        assert_true(all([ca['alias'] for ca in response if ca['alias'] in aliases]))

    def restart_gms_service(self):
        self.step.genStep("Restart gms service")
        gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password=self.gms_pwd)
        gms_cli_session.execute("service gms restart")
        time.sleep(30)
        self.step.genInfo(gms_cli_session.before)
        gms_cli_session.execute("service gms status")
        self.step.genInfo(gms_cli_session.before)

    def get_tgs(self, tb_data):
        """
        To get the TGs present in the testbed json
        """
        tgs = []
        for dev in tb_data.keys():
            if tb_data[dev]['role'] == "tgcli":
                tgs.append(tb_data[dev]['name'])
        return tgs

    def add_hosts_in_appliances(self, **kwargs):
        hostname = kwargs.get("hostname", self.est_hostname)
        ip = kwargs.get("est_ip", self.est_ip)
        appliances = kwargs.get("sessions", self.spsessions)
        cmd = "ip host {} {}".format(hostname, ip)
        for sp in appliances:
            self.step.genStep("Adding EST hostname-{} in appliance {}".format(hostname, sp.hostname))
            sp.execute("configure t")
            sp.execute(cmd)
            sp.execute("exit")

    def run_est_server(self, **kwargs):
        """
        To run/start EST server
        """
        tg = kwargs.get("session", self.est_server)
        # port = kwargs.get("port", self.est_port)
        if self.verify_est_server_status(session=tg):
            self.stop_est_server(session=tg)
        commands = ["cd {}".format(self.est_server_path), "service firewalld stop", self.run_est_cmd + " &"]
        for cmd in commands:
            tg.execute(cmd)
        if not self.verify_est_server_status(session=tg):
            raise Exception("Running EST server failed")

    def verify_est_server_status(self, **kwargs):
        """
        Verify EST server port 8085 is listening.
        """
        tg = kwargs.get("session", self.est_server)
        port = kwargs.get("port", self.est_port)
        cmd = "netstat -anp | grep {}".format(port)
        response = tg.execute(cmd)
        pattern = (r"0.0.0.0\:") + port + r".*LISTEN\s*(\d{1,8})\/estserver"
        result = re.search(pattern, response)
        if result is None:
            self.step.genInfo("EST server is not running")
            status = False
        else:
            self.step.genInfo("EST server port {} is listening in pid {}".format(port, result.group(1)))
            status = True
        return status

    def stop_est_server(self, **kwargs):
        """
        Stop the EST server
        """
        tg = kwargs.get("session", self.est_server)
        port = kwargs.get("port", self.est_port)
        cmd = "netstat -anp | grep {}".format(port)
        response = tg.execute(cmd)
        pattern = (r"0.0.0.0\:") + port + r".*LISTEN\s*(\d{1,8})\/estserver"
        result = re.search(pattern, response)
        if result:
            self.step.genInfo("Stopping EST server - pid {}".format(result.group(1)))
            tg.execute("kill -9 {}".format(result.group(1)))
        else:
            self.step.genInfo("EST server is not running")

    def create_est_ca_cert(self, **kwargs):
        """
        To create new CA certificate of EST server.
        """
        tg = kwargs.get("session", self.est_server)
        tg.execute("cd {}".format(self.est_server_path))
        self.step.genStep("Deleting the old EST CA directory")
        tg.execute("rm -rf estCA")
        self.step.genStep("Creating new EST CA using {}".format(self.create_estCA_cmd))
        tg.execute_with_custom_prompt(self.create_estCA_cmd, "Press any key...", timeout=5)
        tg.execute_with_custom_prompt("", "server]#", timeout=5)
        self.step.genInfo("Reconnecting to TGs")
        clearAllTgInfos(self.tgs_info)
        self.tgs_info = createSpecificTgInfos(self.tg_names, 'full')
        for i in self.tgs_info:
            if i['tgsess'].session['name'] == self.est_server.session['name']: self.est_server = tg = i['tgsess']
        tg.execute("cd {}".format(self.est_ca_path))
        tg.execute("cat {}".format(self.estCA_cert))
        est_ca_crt = (tg.execute("cat {}".format(self.estCA_cert))).replace('\r', '')
        self.add_del_custom_ca_trust_store(self.estCA_alias, est_ca_crt)
        self.restart_gms_service()
        time.sleep(30)
        self.verify_custom_ca_turst_store([self.estCA_alias])

    def get_appliance_end_entity_certs(self, **kwargs):
        """
        To get generated end-entity certificates of appliances
        """
        id = kwargs.get("appliance_id")
        self.step.genStep("Get End-Entity certficates for the appliance {}".format(id))
        response = getGmsRestSession(GmsRestURL.GET_APPLIANCE_END_ENTITY%(id))
        self.step.genInfo("GET data of END-ENTITY Certificates: \n{}".format(response))
        return response

    def __verifyFlowCount(self, port_index=0, expected=0, tunnel='a2b'):
        flows = self.getFlows([3, 9, 16, 27], other_app='no', ports=self.ports[port_index])
        self.step.genStep("Get Flows: %s" % flows)
        flow_cnt = 0
        flow_tun = ''
        for flow in flows:
            if self.binApp[port_index] in flow[0] and flow[1] == self.tga_eth1 and flow[2] == self.tgb_eth1:
                self.step.genStep("Matched Flow: %s" % flow)
                flow_cnt += 1
                flow_tun = flow[3]
        assert_equal(flow_cnt, expected)
        if tunnel != '':
            assert_equal(flow_tun, tunnel)



    def delete_appliance_end_entity_certs(self, **kwargs):
        """
        To delete end-entity certficate of appliance
        """
        id = kwargs.get("appliance_id")
        label = kwargs.get("label")
        self.step.genStep("Delete End-Entity certficates for the appliance {}".format(id))
        deleteGmsRestSession(GmsRestURL.DELETE_APPLIANCE_END_ENTITY % (id, label))

    def get_audit_log(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        for log in result:
            self.step.genInfo(log)
        return result

    def verify_audit_log(self, **kwargs):
        """
        Verify the audit log
        """
        name = kwargs.get("action", "End Entity Profile")
        label = kwargs.get("label")
        i = 0
        status = False
        while i < 10:
            response = self.get_audit_log(duration=5+i)
            for entry in response:
                if entry["name"] == name:
                    if entry['description'] == 'End Entity Profile - created':
                        value = entry['result']
                        # pattern = r'Details\:\sEndEntityProfile\s\[(.*)\]'
                        pattern = r'New End Entity Profile created: {}'.format(label)
                        if (re.search(pattern, value)) and (entry["taskStatus"] == "COMPLETED"):
                            self.step.genInfo("Audit log verification for {} \'{}\' creation is "
                                              "success".format(name, label))
                            status = True
                            break
            if not status:
                i += 1
                self.step.genInfo("Retry:{} audit log verification.".format(i))
                time.sleep(5)
                continue
            break
        return status

    @retry(Exception, delay=20, tries=5)
    def verify_appliance_log(self, **kwargs):
        """
        To verify EST enrollment successful log message on the appliances.
        """
        session = kwargs.get("session")
        label = kwargs.get("profile")
        status = False
        # applianceCliToShell(session)
        # cmd = "grep -i \"EST enrollment successful for profile \" /var/log/messages"
        cmd = "show log-list matching \"EST enrollment successful\""
        pattern = r".*EST enrollment successful for profile {}".format(label)
        response = session.execute(cmd)
        if re.search(pattern, response) is not None:
            self.step.genInfo("Verified EST enrollment for the profile {} in appliance "
                              "{}".format(label, session.hostname))
            status = True
        else:
            raise Exception("Log verification failed for EST enrollment profile {} in the appliance "
                         "{}. Retrying!!".format(label, session.hostname))
        return status


    @retry(Exception, delay=30, tries=5)
    def verify_appiance_end_entity_cert(self, **kwargs):
        """
        Verify the end-entity cert generated for appliance.
        """
        id = kwargs.get("id")
        est_server = kwargs.get("est_server", self.est_server)
        label = kwargs.get("label", self.def_est_profile)
        status = False
        data = self.get_appliance_end_entity_certs(appliance_id=id)
        self.step.genStep("Verifying appliance {} generated end-entity cert".format(id))
        if len(data) != 0:
            for cert in data:
                if cert["label"] == label:
                    if (cert["status"] == "") and (cert["issuer"] != None) and (cert["digitallySigned"] is True):
                        self.step.genInfo("End-Entity Certificate generated for appliance {}".format(id))
                        self.step.genInfo("Generated END-ENTITY certificate:\n "
                                          "{}".format(cert["certificateAttributes"]["cert_base64"]))
                        status = True
                    else:
                        self.run_est_server(session=est_server)
                        raise Exception("End-Entity certificate verification failed for appliance {}. "
                                        "Retrying!!".format(id))
                else:
                    continue
        else:
            raise Exception("No Label {} found. Retrying!!".format(label))
        return status

    def enable_disable_custom_ca_trust_store(self, enable=True):
        """
        To enable / disable custom CA trust store in orchetrator
        """
        self.step.genInfo("Adding default CA certs and enable Custom Trust Store")
        response = getGmsRestSession(GmsRestURL.DEFAULT_CA_CERTS)
        count = 0
        for cert in response:
            count += 1
            data = {"alias": cert['alias'], "key": cert['key'], "id": None}
            self.step.genInfo("Adding default certs to Custom CA trust store-{}: {}".format(count, data))
            postGmsRestSession(GmsRestURL.ADD_CUSTOM_CA_CERT_STORE, data)
        data = {"enabled": enable}
        postGmsRestSession(GmsRestURL.CUSTOM_TRUST_ENABLE, data)

    def create_est_server(self, **kwargs):
        """
        To Create EST server in the orchestrator.
        """
        try:
            server_name = kwargs.get("name", self.est_hostname)
            hostname = kwargs.get("hostname", self.est_hostname)
            port = kwargs.get("port", 8085)
            username = kwargs.get("user", self.est_username)
            password = kwargs.get("password", self.est_pwd)
            retry_interval = kwargs.get("retry_interval", 30)
            delete = kwargs.get("delete", False)
            modify = kwargs.get("modify", False)
            if not delete:
                data = {"name": server_name, "hostname": hostname, "port": port, "username": username,
                        "password": password, "challenge_password": "", "arbitrary_label": "",
                        "arbitrary_label_enrollment": "", "arbitrary_label_reenrollment": "",
                        "retry_interval": retry_interval}
                if modify:
                    self.step.genStep("Modify EST SERVER PAYLOAD: \n {}".format(data))
                    putGmsRestSession(GmsRestURL.ADD_EST_SERVER, data)
                else:
                    self.step.genStep("ADDING EST SERVER PAYLOAD: \n {}".format(data))
                    postGmsRestSession(GmsRestURL.ADD_EST_SERVER, data)
            else:
                self.step.genStep("Deleting EST SERVER {}.".format(server_name))
                deleteGmsRestSession(GmsRestURL.DELETE_EST_SERVER % (server_name))
        except Exception as error:
            raise Exception("Creating/Deleting EST server failed due to: \n {}".format(error))

    def create_end_entity_profile(self, **kwargs):
        """
        To create end-entity profile in orchestrator
            {"label":"TC01","purpose":"sd_wan",
            "csr_attrs":"rsa_2048_with_sha256","est_server_profiles":{"0":"test_automation"},
            "reenrollment_threshold_perc":75,"global_san_email_domain":"hpe.com"}
        """
        try:
            label = kwargs.get("label", self.def_est_profile)
            purpose = kwargs.get("purpose", "sd_wan")
            attrs = kwargs.get("attrs", "rsa_2048_with_sha256")
            est_servers = kwargs.get("est_servers")
            domain = kwargs.get("domain", "hpe.com")
            modify = kwargs.get("modify", False)
            data = {"label": label,
                    "purpose": purpose, "csr_attrs": attrs,
                    "est_server_profiles": {str(est_servers.index(i)): i for i in est_servers},
                    "reenrollment_threshold_perc": 75,
                    "global_san_email_domain": domain}
            if modify:
                self.step.genStep("Modify END-ENTITY PROFILE PAYLOAD: \n {}".format(data))
                putGmsRestSession(GmsRestURL.ADD_END_ENTITY_PROFILE, data)
            else:
                self.step.genStep("END-ENTITY PROFILE PAYLOAD: \n {}".format(data))
                postGmsRestSession(GmsRestURL.ADD_END_ENTITY_PROFILE, data)
        except Exception as error:
            raise Exception("Creating End-entity profile failed due to: \n {}".format(error))

    def delete_end_entity_profile(self, **kwargs):
        """
        To delete appliances End-entity profile
        """
        label = kwargs.get("label")
        self.step.genStep("Deleting End-Entity profile {}.".format(label))
        deleteGmsRestSession(GmsRestURL.DELETE_END_ENTITY_PROFILE%(label))

    def add_ipsec_tunnel(self, sps, **kwargs):
        """
        To add Ipsec tunnel using end_entity certs from appliance UI
        """

        local_vrf = kwargs.get("local_vrf", 0)
        ipsec_suiteb = kwargs.get("ipsec_suiteb", "none")
        exchange_mode = kwargs.get("exchange_mode", "aggressive")
        ike_aalg = kwargs.get("ike_auth", "sha1")
        ike_ealg = kwargs.get("ike_encrypt", "default")
        ipsec_auth = kwargs.get("ipsec_auth", "sha1")
        ipsec_encrypt = kwargs.get("ipsec_encrypt", "")
        ike_prf = kwargs.get("ike_prf", "auto")
        cn = kwargs.get("ids", [])
        end_entity_certs = kwargs.get("certs", [])
        tun_alias = kwargs.get("alias", [])
        gms = kwargs.get("gms", False)
        nepk = kwargs.get("nepk", self.nepk_list)
        dhgroup = kwargs.get("dhgroup", "14")
        pfs_group = kwargs.get("pfs_group", "14")
        est = kwargs.get("est", False)

        for i, sp in enumerate(sps.copy()):
            alias = tun_alias[i] if tun_alias else ("a2b" if i == 0 else "b2a")
            src_ip = self.wan_ips[0] if "ecva" in sp["name"].casefold() else self.wan_ips[1]
            dest_ip = [i for i in self.wan_ips if i != src_ip][0]
            if not est:
                local_ike_id = "CN="+(cn[0] if "ecva" in sp["name"].casefold() else cn[1]) if cn else \
                    ("CN="+self.default_cn[0] if "ecva" in sp["name"].casefold() else "CN="+self.default_cn[1])
                remote_ike_id = "CN="+[i for i in cn if i != local_ike_id][0] if cn else \
                    ["CN="+i for i in self.default_cn if "CN="+i != local_ike_id][0]
                cert_label = end_entity_certs[i] if end_entity_certs else self.default_labels[i]
            else:
                local_ike_id = (cn[0] if "ecva" in sp["name"].casefold() else cn[1]) if cn else \
                    (self.default_est_cn[0] if "ecva" in sp["name"].casefold() else self.default_est_cn[1])
                remote_ike_id = [i for i in cn if i != local_ike_id][0] if cn else \
                    [i for i in self.default_est_cn if i != local_ike_id][0]
                cert_label = end_entity_certs[0]
            data = {
                    alias: {
                        "alias": alias,
                        "mode": "ipsec",
                        "source": src_ip,
                        "local_vrf": local_vrf,
                        "destination": dest_ip,
                        "ipsec_suite_b": ipsec_suiteb,
                        "admin": "up",
                        "pkt": {
                            "fec_enable_str": "disable",
                            "reorder_wait": 100,
                            "fec_reset_intvl": 10,
                            "fec_max_ratio": 10,
                            "fec_min_ratio": 0
                        },
                        "threshold": {
                            "retry_count": 30,
                            "fastfail": 0,
                            "latency": 0,
                            "loss": 0,
                            "jitter": 0,
                            "fastfail-wait-base": 150,
                            "fastfail-wait-rtt": 2
                        },
                        "ctrl_pkt": {
                            "dscp": "be"
                        },
                        "auto_mtu": True,
                        "max_bw_auto": True,
                        "min_bw": 100,
                        "udp_dest_port": 4163,
                        "udp_flows": 256,
                        "ipsec_enable": True,
                        "ipsec": {
                            "security": {
                                "ah": {
                                    "algorithm": ipsec_auth
                                },
                                "esp": {
                                    "algorithm": ipsec_encrypt
                                }
                            },
                            "ipsec_suite_b": ipsec_suiteb,
                            "lifetime": 360,
                            "lifebytes": 0,
                            "pfs": True,
                            "pfsgroup": pfs_group,
                            "ike_aalg": ike_aalg,
                            "ike_ealg": ike_ealg,
                            "ike_version": 2,
                            "ike_prf": ike_prf,
                            "dhgroup": dhgroup,
                            "ike_lifetime": 360,
                            "dpd_delay": 10,
                            "dpd_retry": 3,
                            "id_type": "address",
                            "id_str": "",
                            "exchange_mode": exchange_mode,
                            "ike_id_local": local_ike_id,
                            "ike_id_remote": remote_ike_id
                        },
                        "ipsec_arc_window": "8192",
                        "psk_or_cert": 1,
                        "cert_label": cert_label
                    }
                }
            if self.is_944:
                data[alias]["peerAuthModes"] = [1]
            self.step.genInfo("IPsec tunnel creation Payload data for {}: \n{}".format(sp['name'], data))
            if not gms:
                response = appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data, sp)
                self.step.genInfo(response)
            else:
                response = postGmsRestSession(GmsRestURL.SET_UNDERLAY_TUNNELS% (nepk[i]), data)
                self.step.genInfo(response)

    def deleteTunnels(self, sps, gms=False, **kwargs):
        """
        Delete all tunnels.
        :return: None
        """
        nepk = kwargs.get("nepk", self.nepk_list)

        self.step.genStep("Delete all tunnels.")
        for i, sp in enumerate(sps):
            tunnels = [x for x in list(applianceGetBySp(RestURL.TUNNELS, sp).keys()) if "default" not in x and "pass-through" not in x]
            if gms:
                postGmsRestSession(GmsRestURL.DEL_UNDERLAY_TUNNELS % (nepk[i]), tunnels)
            else:
                appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, tunnels, sp)
        time.sleep(10)

    def deny_appliance_to_est_server(self, **kwargs):
        """
        To add firewall rule in the appliance to deny the reachability to EST server
        """
        deny = kwargs.get("deny", True)
        session = kwargs.get("sps")
        est_server = kwargs.get("est_server")
        if deny:
            self.step.genInfo("Add iptables reject rule")
            cmd = "iptables -A INPUT -s {} -j REJECT".format(est_server)
        else:
            self.step.genInfo("Delete iptables reject rule")
            cmd = "iptables -D INPUT -s {} -j REJECT".format(est_server)
        applianceCliToShell(session)
        session.execute("iptables -F")
        session.execute(cmd)
        applianceShellToCli(session)

    def Setup_CA(self, session, *kwargs):
        """
        Setting CA on TG
            -Root CA , Intermediate CA, OCSP responder creation
        """
        ocsp_commands = ["openssl req -new -nodes -out ocspSigning.csr -keyout ocspSigning.key",
                         "openssl ca -keyfile rootCA.key -cert rootCA.crt -in ocspSigning.csr -out ocspSigning.crt"
                         " -extensions v3_ocsp -config validation.conf"]
        int_ocsp_commands = ["openssl req -new -nodes -out ocspSigning.csr -keyout ocspSigning.key",
                             "openssl ca -keyfile ../intCA.key -cert ../intCA.crt -in ocspSigning.csr -out ocspSigning.crt"
                             " -extensions v3_ocsp -config validation.conf"]
        cr_commands = ["mkdir -p demoCA/newcerts", "echo 01 > demoCA/serial", "touch demoCA/index.txt"]
        root_ca_commands = ["openssl genrsa -out rootCA.key 2048",
                            "openssl req -new -x509 -days 3650 -key rootCA.key -out rootCA.crt -extensions v3_req "
                            "-config root_validation.conf"]
        int_ca_commands = ["openssl genrsa -out intCA.key 2048", "openssl req -new -x509 -days 3650 -key intCA.key"
                                                                 " -out intCA.crt -config validation.conf",
                           "openssl x509 -x509toreq -in intCA.crt -out intCA.csr -signkey intCA.key",
                           "openssl ca -batch -startdate 150813080000Z -enddate 250813090000Z -keyfile rootCA.key -cert"
                           " rootCA.crt -extensions v3_int_req -config validation.conf -notext -out intCA.crt -infiles "
                           "intCA.csr"]
        name = [dir for dir in session.execute("ls").split('  ') if dir.lower() == self.ca_dir_names.lower()]
        if len(name) > 0: session.execute("rm -rf {}".format(name[0]))
        self.step.genStep("Creating directory \"{}\"".format(self.ca_dir_names))
        session.execute("mkdir {}".format(self.ca_dir_names))
        session.execute("cd {}".format(self.ca_dir_names))
        for cmd in cr_commands: session.execute(cmd)
        self.step.genInfo("***************************************************************************")
        self.step.genInfo("**\t \t rootCA creation \t \t**")
        self.step.genInfo("***************************************************************************")
        val_conf = open("testsuites/system/vxoa/PKI_phase2/{}".format(self.root_validation_conf), "r")
        session.execute("echo -e \"{}\" > root_validation.conf".format(val_conf.read()))
        val_conf.close()
        session.execute(root_ca_commands[0])
        self.step.genInfo("Generated \"rootCA.key\" successfully.")
        """
        session.execute_with_custom_prompt(root_ca_commands[1], "Country Name (2 letter code) [AU]:", timeout=5)
        session.execute_with_custom_prompt('US', "State or Province Name (full name) [Some\-State]:",
                                           timeout=5)
        session.execute_with_custom_prompt('CL', "Locality Name \(eg\, city\) \[\]:", timeout=5)
        session.execute_with_custom_prompt('SJ', "Organization Name \(eg\, company\) "
                                            "[Internet Widgits Pty Ltd]:", timeout=5)
        session.execute_with_custom_prompt("HPE Inc", "Organizational Unit Name \(eg\, section\) \[\]:", timeout=5)
        session.execute_with_custom_prompt("Ecorg", "Common Name \(e\.g\. server FQDN or YOUR name\) \[\]:",
                                           timeout=5)
        session.execute_with_custom_prompt(self.ca_cn, "Email Address \[\]:", timeout=5)
        session.execute_with_custom_prompt(lab_credentials.get('pki_email'), "{}#".format(self.ca_dir_names), timeout=5)
        """
        session.execute(root_ca_commands[1])
        self.step.genInfo("Generated \"rootCA.crt\" successfully.")
        val_conf = open("testsuites/system/vxoa/PKI_phase2/{}".format(self.validation_conf), "r")
        session.execute("echo -e \"{}\" > validation.conf".format(val_conf.read()))
        val_conf.close()
        self.step.genInfo("***************************************************************************")
        self.step.genInfo("**\t \t Creating Root OCSP server \t \t**")
        self.step.genInfo("***************************************************************************")
        session.execute_with_custom_prompt(ocsp_commands[0], "Country Name (2 letter code) [AU]:", timeout=5)
        session.execute_with_custom_prompt('US', "State or Province Name (full name) [Some\-State]:",
                                           timeout=5)
        session.execute_with_custom_prompt('WD', "Locality Name \(eg\, city\) \[\]:", timeout=5)
        session.execute_with_custom_prompt('SJ', "Organization Name \(eg\, company\) "
                                                 "[Internet Widgits Pty Ltd]:", timeout=5)
        session.execute_with_custom_prompt("HPE Inc", "Organizational Unit Name \(eg\, section\) \[\]:", timeout=5)
        session.execute_with_custom_prompt("Ecorg", "Common Name \(e\.g\. server FQDN or YOUR name\) \[\]:",
                                           timeout=5)
        session.execute_with_custom_prompt(self.ca_cn + "rootOCSP", "Email Address \[\]:", timeout=5)
        session.execute_with_custom_prompt(lab_credentials.get('pki_email'), " A challenge password \[\]:",
                                           timeout=5)
        session.execute_with_custom_prompt("", "An optional company name \[\]:")
        session.execute_with_custom_prompt("", "{}#".format(self.ca_dir_names), timeout=5)
        session.execute_with_custom_prompt(ocsp_commands[1], "Sign the certificate? \[y\/n\]:", timeout=5)
        session.execute_with_custom_prompt("y", "1 out of 1 certificate requests certified, commit? \[y\/n\]",
                                           timeout=5)
        session.execute_with_custom_prompt("y", " {}]#".format(self.ca_dir_names), timeout=5)
        self.step.genInfo("Generated Root OCSP signing key and cert.")
        self.step.genInfo("Reconnecting to TGs")
        clearAllTgInfos(self.tgs_info)
        self.tgs_info = createSpecificTgInfos(self.tg_names, 'full')
        # self.tg_ses.clear()
        # for tg in self.tgs_info:
        #     self.tg_ses.append(tg['tgsess'])
        session = self.ca_session = self.tgs_info[1]['tgsess']
        session.execute("cd {}".format(self.ca_dir_names))
        self.step.genInfo("***************************************************************************")
        self.step.genInfo("**\t \t IntCA creation \t \t**")
        self.step.genInfo("***************************************************************************")
        session.execute(int_ca_commands[0])
        self.step.genInfo("Generated \"intCA.key\" successfully.")
        session.execute(int_ca_commands[1])
        """
        session.execute_with_custom_prompt(int_ca_commands[1], "Country Name (2 letter code) [AU]:", timeout=5)
        session.execute_with_custom_prompt('US', "State or Province Name (full name) [Some\-State]:",
                                           timeout=5)
        session.execute_with_custom_prompt('CL', "Locality Name \(eg\, city\) \[\]:", timeout=5)
        session.execute_with_custom_prompt('SJ', "Organization Name \(eg\, company\) "
                                            "[Internet Widgits Pty Ltd]:", timeout=5)
        session.execute_with_custom_prompt("HPE Inc", "Organizational Unit Name \(eg\, section\) \[\]:", timeout=5)
        session.execute_with_custom_prompt("Ecorg", "Common Name \(e\.g\. server FQDN or YOUR name\) \[\]:",
                                           timeout=5)
        session.execute_with_custom_prompt("SQA_AUTO8_Automation_int_CN", "Email Address \[\]:", timeout=5)
        session.execute_with_custom_prompt(lab_credentials.get('pki_email'), "{}#".format(self.ca_dir_names), timeout=5)
        """
        self.step.genInfo("Create intermediate-CSR")
        session.execute(int_ca_commands[2])
        self.step.genInfo("Signing IntCSR using rootCA")
        res = session.execute(int_ca_commands[3])
        self.step.genInfo("Signed IntermediateCA certificate is: \n {}".format(res))
        self.step.genInfo("Generated intCA.crt successfully.")
        session.execute("mkdir intCA_dir")
        session.execute("cd intCA_dir")
        val_conf = open("testsuites/system/vxoa/PKI_phase2/{}".format(self.validation_conf), "r")
        session.execute("echo -e \"{}\" > validation.conf".format(val_conf.read()))
        val_conf.close()
        for cmd in cr_commands: session.execute(cmd)
        self.step.genInfo("***************************************************************************")
        self.step.genInfo("**\t \t Creating intermediate OCSP server \t \t**")
        self.step.genInfo("***************************************************************************")
        session.execute_with_custom_prompt(int_ocsp_commands[0], "Country Name (2 letter code) [AU]:", timeout=5)
        session.execute_with_custom_prompt('US', "State or Province Name (full name) [Some\-State]:",
                                           timeout=5)
        session.execute_with_custom_prompt('WD', "Locality Name \(eg\, city\) \[\]:", timeout=5)
        session.execute_with_custom_prompt('SJ', "Organization Name \(eg\, company\) "
                                                 "[Internet Widgits Pty Ltd]:", timeout=5)
        session.execute_with_custom_prompt("HPE Inc", "Organizational Unit Name \(eg\, section\) \[\]:", timeout=5)
        session.execute_with_custom_prompt("Ecorg", "Common Name \(e\.g\. server FQDN or YOUR name\) \[\]:",
                                           timeout=5)
        session.execute_with_custom_prompt("SQA_AUTO16_Automation_int_CN_intOCSP", "Email Address \[\]:", timeout=5)
        session.execute_with_custom_prompt(lab_credentials.get('pki_email'), " A challenge password \[\]:",
                                           timeout=5)
        session.execute_with_custom_prompt("", "An optional company name \[\]:")
        session.execute_with_custom_prompt("", "{}#".format(self.ca_dir_names), timeout=5)
        session.execute_with_custom_prompt(int_ocsp_commands[1], "Sign the certificate? \[y\/n\]:", timeout=5)
        session.execute_with_custom_prompt("y", "1 out of 1 certificate requests certified, commit? \[y\/n\]",
                                           timeout=5)
        session.execute_with_custom_prompt("y", " {}]#".format(self.ca_dir_names), timeout=5)
        self.step.genInfo("Generated OCSP signing key and cert.")
        self.step.genInfo("Reconnecting to TGs")
        clearAllTgInfos(self.tgs_info)
        self.tgs_info = createSpecificTgInfos(self.tg_names, 'full')
        # self.tg_ses.clear()
        # for tg in self.tgs_info:
        #     self.tg_ses.append(tg['tgsess'])
        session = self.ca_session = self.tgs_info[1]['tgsess']
        session.execute("cd {}".format(self.ca_dir_names))
        self.stop_ocsp_server(session)
        self.run_ocsp_server(session)
        self.run_ocsp_server(session, ca="intCA.crt", port="8090", dir_name="~/CA_Setup/intCA_dir/demoCA/index.txt")
        assert_true(self.verify_ocsp_server_status(session, self.ocsp_ports), "Unable to start OCSP server")
        root_crt = (session.execute("cat {}".format(self.ca_certs[0]))).replace('\r', '')
        int_crt = (session.execute("cat {}".format(self.ca_certs[1]))).replace('\r', '')
        self.step.genStep("Copying CA certs to GMS under /home/gms")
        gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password=self.gms_pwd)
        gms_cli_session.execute("cd /home/gms")
        session.execute("cd /root/{}".format(self.ca_dir_names))
        gms_cli_session.execute("echo \"{}\" > rootCA.crt".format(root_crt))
        gms_cli_session.execute("sed -i \'/^$/d\' rootCA.crt")
        gms_cli_session.execute("echo \"{}\" > intCA.crt".format(int_crt))
        gms_cli_session.execute("sed -i \'/^$/d\' intCA.crt")
        self.step.genInfo("***************************************************************************")
        self.step.genInfo("**\t \t         Uploading rootCA & IntermediateCA                        **\n"
                          "**\t \t         in custom trust store on orchestrator. \t \t             **")
        self.step.genInfo("***************************************************************************")
        # self.enable_disable_custom_ca_trust_store()
        self.add_del_custom_ca_trust_store("sqaauto16rootcrt", root_crt)
        self.add_del_custom_ca_trust_store("sqaauto16intcrt", int_crt)
        self.restart_gms_service()
        time.sleep(10)
        self.verify_custom_ca_turst_store(["sqa_auto16_root_crt", "sqa_auto16_int_crt"])
        self.step.genInfo("Wait for the appliances to sync custom CA store")
        time.sleep(180)

    def generate_csr_for_appliance(self, nepk, **kwargs):
        """
        To generate/Delete CSR for the given appliance in the orchestrator.

                Payload data: {
                        "label": "ecvb_new_crt_ee",
                        "purpose": "general",
                        "est": false,
                        "gms_marked": false,
                        "common_name": "auto8_ecvb",
                        "subject_alternative_name": "IP:<redacted-ip>",
                        "csr_attrs": "rsa_2048_with_sha256",
                        "organization": "",
                        "organizational_unit_name": "",
                        "country": "",
                        "state": "",
                        "locality": ""
                        }
        """
        label = kwargs.get("label")
        common_name = kwargs.get("common_name")
        san = kwargs.get("san")
        algorithm = kwargs.get("algorithm", "rsa_2048_with_sha256")
        org_name = kwargs.get("org_name", "")
        org_unit_name = kwargs.get("org_unit_name", "")
        country = kwargs.get("country", "")
        state = kwargs.get("state", "")
        locality = kwargs.get("locality", "")
        delete = kwargs.get("delete", False)
        data = {
                        "label": label,
                        "purpose": "general",
                        "est": False,
                        "gms_marked": False,
                        "common_name": common_name,
                        "subject_alternative_name": san,
                        "csr_attrs": algorithm,
                        "organization": org_name,
                        "organizational_unit_name": org_unit_name,
                        "country": country,
                        "state": state,
                        "locality": locality
                        }
        if delete:
            self.step.genInfo("Deleting End-Entity for appliance {}.".format(nepk))
            deleteGmsRestSession(GmsRestURL.DELETE_APPLIANCE_END_ENTITY % (nepk, label))
        else:
            self.step.genInfo("Adding End-Entity CSR for appliance {}.".format(nepk))
            self.step.genInfo("Post data: \n {}".format(data))
            postGmsRestSession(GmsRestURL.APPLIANCE_END_ENTITY % nepk, [data])

    def sign_csr_and_upload(self, session, label, **kwargs):
        """
        Generate the end-entity certificate for the appliance using
        the CSR generated in orchestrator.
        :params:
            sessions: Session objects of the appliance in list.
            labels: Label names(str) of end-entity certs in list.
        """
        appliance = kwargs.get("appliance", None)
        upload = kwargs.get("upload", True)
        config_file = kwargs.get("conf_file", "validation.conf")
        root_ca = kwargs.get("root_ca", False)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        if not root_ca:
            cmd = "openssl ca -keyfile ../intCA.key -cert ../intCA.crt -in {}.csr " \
                  "-out {}.pem -config {} -extensions v3_end_ent".format(label, label, config_file)
        else:
            cmd = "openssl ca -keyfile rootCA.key -cert rootCA.crt -in {}.csr " \
                  "-out {}.pem -config {} -extensions v3_end_ent".format(label, label, config_file)
        nepk = [app['id'] for app in appliances if app['hostName'] == appliance]
        if not root_ca:
            session.execute("cd /root/CA_Setup/intCA_dir")
        else:
            session.execute("cd /root/CA_Setup")
        try:
            i = 1
            while i <= 10:
                if appliance is not None:
                    self.step.genInfo("Try {} to get CSR".format(str(i)))
                    csr = self.get_csr_from_orch(label=label, nepk_id=nepk[0])
                else:
                    self.step.genInfo("Try {} to get CSR".format(str(i)))
                    csr = self.get_csr_from_orch(label=label, appliance=False)
                if csr is None:
                    if i == 10: raise Exception("CSR not found in orchestrator")
                    i += 1
                    time.sleep(10)
                    continue
                else:
                    break
            session.execute("echo \"{}\" > {}.csr".format(csr, label))
            self.step.genInfo("Created {}.csr file in directory {}".format(label, self.ca_dir_names))
            session.execute_with_custom_prompt(cmd, "Sign the certificate? [y/n]:", timeout=5)
            session.execute_with_custom_prompt("y", "1 out of 1 certificate requests certified, commit? [y/n]", timeout=5)
            value = session.execute("y")
            self.step.genInfo("RESPONSE: \n{}".format(value))
            self.step.genInfo("End_Entity pem generated for label {}".format(label))
            self.step.genStep("Generating ordered pem file")
            root_cert = session.execute("cat /root/CA_Setup/{}".format(self.ca_certs[0]))
            int_cert = session.execute("cat /root/CA_Setup/{}".format(self.ca_certs[1]))
            end_cert = session.execute("grep -r \"BEGIN CERTIFICATE\" -A  30 {}.pem".format(label))
            order_pem = "\n".join([end_cert, int_cert, root_cert])
            session.execute("echo \"{}\" > order_{}.pem".format(order_pem, label))
            session.execute("sed -i \'/^$/d\' order_{}.pem".format(label))
            if upload:
                if appliance is not None:
                    self.upload_signed_end_entity(session, nepk=nepk[0], label=label)
                else:
                    self.upload_signed_end_entity(session, label=label)
        except Exception as error:
            raise Exception("Exception in generating end-entity certificate: %s" % error)

    def get_csr_from_orch(self, **kwargs):
        """
        GET the CSR - certificate base64 from the GMS
        """
        output = None
        appliance = kwargs.get("appliance", True)
        label = kwargs.get("label")
        nepk = kwargs.get("nepk_id")
        if appliance:
            response = getGmsRestSession(GmsRestURL.APPLIANCE_END_ENTITY % nepk)
        else:
            response = getGmsRestSession(GmsRestURL.GMS_END_ENTITY)
        self.step.genInfo("GET data of CSRs: \n {}".format(response))
        for val in response:
            if val["label"] == label:
                output = val["csrAttributes"]["csr_base64"].strip()
        return output

    def upload_signed_end_entity(self, session, **kwargs):
        nepk = kwargs.get("nepk", None)
        label = kwargs.get("label")
        session.execute("cd /root/CA_Setup/intCA_dir")
        final_pem = session.execute("cat order_{}.pem".format(label))
        name = "order_{}.pem".format(label)
        os.system('echo "%s" > /tmp/%s' % (final_pem, name))
        file_name = "/tmp/{}".format(name)
        bin_content = open(file_name, "rb")
        if nepk is not None:
            self.step.genInfo("Uploading signed End-entity for appliance")
            postGMSRestSessionFileUpload(GmsRestURL.UPLOAD_END_ENTITY % (nepk, label, file_name), bin_content)
        else:
            self.step.genInfo("Uploading signed End-entity for Orchestrator")
            postGMSRestSessionFileUpload(GmsRestURL.UPLOAD_GMS_END_ENTITY % (label, file_name), bin_content)
        bin_content.close()
        time.sleep(30)

    def run_ocsp_server(self, session, **kwargs):
        ca = kwargs.get("ca", "rootCA.crt")
        port = kwargs.get('port', '8080')
        dir_name = kwargs.get('dir_name', "~/CA_Setup/demoCA/index.txt")
        cert = kwargs.get("cert", "ocspSigning.crt")
        key = kwargs.get("key", "ocspSigning.key")
        if port != "8080":
            session.execute("cd intCA_dir")
            cmd = "openssl ocsp -index {} -port {} -rsigner {} -rkey " \
                  "{} -CA ../{} -text -out log.txt &".format(dir_name, port, cert, key, ca)
        else:
            cmd = "openssl ocsp -index {} -port {} -rsigner {} -rkey " \
                  "{} -CA {} -text -out log.txt &".format(dir_name, port, cert, key, ca)
        self.step.genInfo("Disable firewalld in TG")
        session.execute("service firewalld stop")
        time.sleep(10)
        fw_status = session.execute("service firewalld status")
        self.step.genInfo(fw_status)
        session.execute(cmd)
        session.execute("cd /root/CA_Setup/")
        time.sleep(30)

    def verify_ocsp_server_status(self, session, ports):
        status = []
        for port in ports:
            response = session.execute("netstat -anp | grep {}".format(port))
            pattern = (r"0.0.0.0\:")+port+r".*LISTEN\s*(\d{1,8})\/openssl"
            result = re.search(pattern, response)
            if result is None:
                self.step.genInfo("OCSP server is not running")
                status.append(False)
            else:
                self.step.genInfo("OCSP server is running in pid {}".format(result.group(1)))
                status.append(True)
        return all(status)

    def stop_ocsp_server(self, session):
        for port in self.ocsp_ports:
            response = session.execute("netstat -anp | grep {}".format(port))
            pattern = (r"0.0.0.0\:")+port+r".*LISTEN\s*(\d{1,8})\/openssl"
            result = re.search(pattern, response)
            if result:
                pid = result.group(1)
                self.step.genInfo("Stopping OCSP server - pid {}".format(pid))
                session.execute("kill -9 {}".format(pid))
            else:
                self.step.genInfo("OCSP server is not running")

    def check_ecv_version(self, spsession, comVer):
        """
            Compare the current appliance version with the given version
            spsession: session connected to appliance
            return: True, current version >=(beyond or equal to) given version
                    False, current version <(previous to) given version
        """
        sp_version = ''
        for num in range(1, 10):
            sp_version = spsession.execute("show version concise", timeout=60)
            curVer = re.findall(r'[0-9._]+', sp_version, re.M)
            if curVer:
                break
            else:
                time.sleep(10)
        curVer = curVer[0]
        if curVer.startswith(comVer) or curVer > comVer:
            self.step.genInfo("Version is {}".format(curVer))
            return True
        else:
            self.step.genInfo("Version is {}".format(curVer))
            return False

