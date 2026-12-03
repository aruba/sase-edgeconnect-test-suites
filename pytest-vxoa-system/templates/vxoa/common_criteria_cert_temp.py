import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
import gmsCliHelper
import itertools
import os
import re
import base64
import time

class common_criteria_cert_temp(unittest.TestCase):
    """
    Library for end-entity certs generation for appliances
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
        self.tgs_info = createSpecificTgInfos(self.tg_names, params_match_rule='full')
        self.gms_usr = next(self.tb_components[i]['root_login']
                            for i in self.tb_components if self.tb_components[i]['role'] == "gmscli")
        self.gms_pwd = next(self.tb_components[i]['root_password']
                            for i in self.tb_components if self.tb_components[i]['role'] == "gmscli")
        self.tg_ses = []
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        self.nepk_list = self.getAllApplianceID(self.sps)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()
        self.is_942 = self.check_ecv_version(self.spsessions[0], '9.4.2')
        self.is_941 = self.check_ecv_version(self.spsessions[0], '9.4.1')
        self.is_944 = self.check_ecv_version(self.spsessions[0], '9.4.4')
        if self.is_942 or self.is_941:
            self.cli_commands = ["cc show", "cc enable", "cc disable"]
        else:
            self.cli_commands = ["show system cc", "system cc enable", "system cc disable"]
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.tun_cli = TunnelsCli()
        self.sp0_wan0_ip = self.getIntfIP(sess=self.spsessions[0], intf="wan0", cli_type='spcli')
        self.sp1_wan0_ip = self.getIntfIP(sess=self.spsessions[1], intf="wan0", cli_type='spcli')
        self.wan_ips = [self.sp0_wan0_ip, self.sp1_wan0_ip]
        self.ca_dir_names = "CA_Setup"
        self.ca_certs = self.drive_data["ca_certs"]
        self.csr_dir = self.drive_data["csr_dir"]
        self.appliance_cn = self.drive_data["app_cn"]
        self.ca_cn = "SQA_AUTO8_Automation_rootCN"
        self.default_cn = ["ecva_auto_cn2", "ecvb_auto_cn2"]
        self.default_labels = ["ecva_auto_test2", "ecvb_auto_test2"]
        self.gms_label = "orch_sqa"
        self.gms_cn = "sqaauto8_gms_cn"
        self.san = self.drive_data["san"][0]
        self.conf_files = self.drive_data['conf_files']
        self.validation_conf = self.drive_data['validation_conf'][0]
        self.root_validation_conf = self.drive_data['validation_conf'][1]
        self.ocsp_ports = ["8080", "8090"]
        self.root_ocsp_url = self.drive_data['root_ocsp'][0]
        self.int_ocsp_url = self.drive_data['int_ocsp'][0]
        self.init()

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

    def get_tgs(self, tb_data):
        """
        To get the TGs present in the testbed json
        """
        tgs = []
        for dev in tb_data.keys():
            if tb_data[dev]['role'] == "tgcli":
                tgs.append(tb_data[dev]['name'])
        return tgs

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

    def generate_csr_for_gms(self, **kwargs):
        """
        CSR creation for GMS- GMS_END_ENTITY
        """
        label = kwargs.get("label")
        common_name = kwargs.get("common_name")
        san = kwargs.get("san", self.san)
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
            self.step.genInfo("Deleting End-Entity for orchestrator")
            deleteGmsRestSession(GmsRestURL.DELETE_GMS_END_ENTITY % (label))
        else:
            self.step.genInfo("Adding End-Entity CSR for orchestrator")
            self.step.genInfo("Post data: \n {}".format(data))
            postGmsRestSession(GmsRestURL.GMS_END_ENTITY, [data])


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

    def generate_end_entity_for_appliance(self, sessions, labels):
        """
        Generate the end-entity certificate for the appliance using
        the CSR generated in orchestrator.
        :params:
            sessions: Session objects of the appliance in list.
            labels: Label names(str) of end-entity certs in list.
        """
        try:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            for (session, label) in itertools.zip_longest(sessions, labels):
                nepk = [app['id'] for app in appliances if app['hostName'] == session.hostname]
                applianceCliToShell(session)
                name = [dir for dir in session.execute("ls").split('  ') if dir in self.ca_dir_names]
                session.execute("cd {}".format(name[0]))
                cmd = "openssl ca -keyfile intCA.key -cert intCA.crt -in {}{}.csr " \
                      "-out {}.pem -config validation.conf -extensions v3_end_ent".format(self.csr_dir[0], label, label)
                session.execute_with_custom_prompt(cmd, "Sign the certificate? [y/n]:", timeout=5)
                session.execute_with_custom_prompt("y", "1 out of 1 certificate requests certified, commit? [y/n]", timeout=5)
                value = session.execute("y")
                self.step.genInfo("RESPONSE: \n{}".format(value))
                self.step.genInfo("End_Entity pem generated for appliance {}".format(session.hostname))
                self.step.genStep("Generating ordered pem file")
                root_cert = session.execute("cat {}".format(self.ca_certs[0]))
                int_cert = session.execute("cat {}".format(self.ca_certs[1]))
                end_cert = session.execute("grep -r \"BEGIN CERTIFICATE\" -A  30 {}.pem".format(label))
                order_pem = "\n".join([end_cert, int_cert, root_cert])
                session.execute("echo \"{}\" > order_{}.pem".format(order_pem, label))
                session.execute("sed -i \'/^$/d\' order_{}.pem".format(label))
                final_pem = session.execute("cat order_{}.pem".format(label))
                name = "order_{}.pem".format(label)
                os.system('echo "%s" > /tmp/%s' % (final_pem, name))
                final_pem = "/tmp/{}".format(name)
                bin_content = open(final_pem, "rb")
                postGMSRestSessionFileUpload(GmsRestURL.UPLOAD_END_ENTITY % (nepk[0], label, final_pem), bin_content)
                bin_content.close()
                applianceShellToCli(session)
                time.sleep(10)
        except Exception as error:
            raise Exception("Exception in generating end-entity certificate: %s" % error)

    def check_cc_mode_gms(self):
        """
        To verify CC mode on GMS from advanced properties
        """
        status = False
        response = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        if response["cc.enable"]:
            status = True
        else:
            self.step.genInfo("Enabling CC mode in GMS")
            response["cc.enable"] = True
            putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, response)
            self.restart_gms_service()
            time.sleep(60)
            response = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
            if response["cc.enable"]: status = True
        return status

    def check_cc_mode_appliance_from_spshell(self, sp):
        """
        To check CC mode on the given appliances
        """
        response = sp.execute(self.cli_commands[0])
        pattern = r"Common Criteria mode\: (Enabled|Disabled)"
        status = True if (re.search(pattern, response)).group(1) == "Enabled" else False
        if not status:
            applianceCliToShell(sp)
            sp.execute(" touch /var/opt/tms/.cc_mode")
            self.step.genStep("Waiting for appliances to get CC enabled")
            time.sleep(30)
            applianceShellToCli(sp)
            nw_response = sp.execute(self.cli_commands[0])
            status = True if (re.search(pattern, nw_response)).group(1) == "Enabled" else False
        return status

    def getIntfIP(self, sess, intf, cli_type='spcli'):
        self.step.genInfo("Get %s interface IP" % intf)
        if cli_type == "spcli":
            intf_detail = sess.execute('show interface %s brief' % intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)', intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask', intf_detail).group(1)
        return intf_ip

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


        for i, sp in enumerate(sps.copy()):
            alias = tun_alias[i] if tun_alias else ("a2b" if i == 0 else "b2a")
            src_ip = self.wan_ips[0] if "ecva" in sp["name"].casefold() else self.wan_ips[1]
            dest_ip = [i for i in self.wan_ips if i != src_ip][0]
            local_ike_id = (cn[0] if "ecva" in sp["name"].casefold() else cn[1]) if cn else \
                (self.default_cn[0] if "ecva" in sp["name"].casefold() else self.default_cn[1])
            remote_ike_id = [i for i in cn if i != local_ike_id][0] if cn else \
                [i for i in self.default_cn if i != local_ike_id][0]
            cert_label = end_entity_certs[i] if end_entity_certs else self.default_labels[i]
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
                            "ike_id_local": "CN="+local_ike_id,
                            "ike_id_remote": "CN="+remote_ike_id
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
            # self.step.genInfo("Delete %s tunnels." % len(tunnels))
            if gms:
                postGmsRestSession(GmsRestURL.DEL_UNDERLAY_TUNNELS % (nepk[i]), tunnels)
            else:
                appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, tunnels, sp)
        time.sleep(10)

    def add_del_custom_ca_trust_store(self, alias, key):
        self.step.genStep("GET ID of the alias")
        response = getGmsRestSession(GmsRestURL.ADD_CUSTOM_CA_CERT_STORE)
        id= [ca['id'] for ca in response if ca['alias'] == alias]
        if len(id) > 0:
            deleteGmsRestSession(GmsRestURL.DEL_CUSTOM_CA_CERT_STORE % (str(id[0])))
            self.restart_gms_service()
        data = {"alias": alias, "key": key}
        self.step.genInfo("Custom CA trust store add data: {}".format(data))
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
        gms_cli_session = gmsCliHelper.createGmsCliSession(user=self.gms_usr, password=self.gms_pwd)
        gms_cli_session.execute("service gms restart")
        time.sleep(30)
        self.step.genInfo(gms_cli_session.before)
        gms_cli_session.execute("service gms status")
        self.step.genInfo(gms_cli_session.before)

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
        val_conf = open("testsuites/system/vxoa/common_criteria_suites/{}".format(self.root_validation_conf), "r")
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
        val_conf = open("testsuites/system/vxoa/common_criteria_suites/{}".format(self.validation_conf), "r")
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
        self.tg_ses.clear()
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        session = self.tg_ses[0]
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
        val_conf = open("testsuites/system/vxoa/common_criteria_suites/{}".format(self.validation_conf), "r")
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
        session.execute_with_custom_prompt("SQA_AUTO8_Automation_int_CN_intOCSP", "Email Address \[\]:", timeout=5)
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
        self.tg_ses.clear()
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        session = self.tg_ses[0]
        session.execute("cd {}".format(self.ca_dir_names))
        self.stop_ocsp_server(session)
        self.run_ocsp_server(session)
        self.run_ocsp_server(session, ca="intCA.crt", port="8090", dir_name="~/CA_Setup/intCA_dir/demoCA/index.txt")
        assert_true(self.verify_ocsp_server_status(session, self.ocsp_ports), "Unable to start OCSP server")
        root_crt = (session.execute("cat {}".format(self.ca_certs[0]))).replace('\r', '')
        int_crt = (session.execute("cat {}".format(self.ca_certs[1]))).replace('\r', '')
        self.step.genStep("Copying CA certs to GMS under /home/gms")
        gms_cli_session = gmsCliHelper.createGmsCliSession(user=self.gms_usr, password=self.gms_pwd)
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
        self.enable_disable_custom_ca_trust_store()
        self.add_del_custom_ca_trust_store("sqaauto8rootcrt", root_crt)
        self.add_del_custom_ca_trust_store("sqaauto8intcrt", int_crt)
        self.restart_gms_service()
        time.sleep(10)
        self.verify_custom_ca_turst_store(["sqa_auto8_root_crt", "sqa_auto8_int_crt"])
        self.step.genInfo("Wait for the appliances to sync custom CA store")
        time.sleep(180)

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

    def copy_signed_certs(self, session, **kwargs):
        """
        To copy the signed certificate to WANEM for performing OCSP requests
        """
        label = kwargs.get("label", None)
        self.wanemsession.execute("rm -rf rootCA.crt intCA.crt *.pem")
        # gms_cli_session = gmsCliHelper.createGmsCliSession(user=self.gms_usr, password=self.gms_pwd)
        # gms_cli_session.execute("cd /root/CA_Setup")
        root_crt = session.execute("cat /root/CA_Setup/rootCA.crt")
        int_crt = session.execute("cat /root/CA_Setup/intCA.crt")
        self.wanemsession.execute("echo \"{}\" > {}".format(root_crt, "rootCA.crt"))
        self.wanemsession.execute("sed -i \'/^$/d\' rootCA.crt")
        self.wanemsession.execute("echo \"{}\" > {}".format(int_crt, "intCA.crt"))
        self.wanemsession.execute("sed -i \'/^$/d\' intCA.crt")
        signed_crt = (session.execute("cat /root/CA_Setup/intCA_dir/{}".format(label+".pem"))).replace('\r', '')
        self.wanemsession.execute("echo \"{}\" > {}".format(signed_crt, label+".pem"))
        self.wanemsession.execute("sed -i \'/^$/d\' {}.pem".format(label))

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

    def set_gms_https_cert(self, label):
        """
        Use end-entity cert of orchestrator as HTTPS certificate.
        """
        self.step.genInfo("Use end-entity {} as Https certificate for Orchestrator.")
        postGmsRestSession(GmsRestURL.GMS_HTTPS_CERT % label, '')
        self.restart_gms_service()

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

    def check_cc_mode_appliance(self, sp):
        """
        Enabling CC mode using CLI on the given appliance
        """
        self.step.genStep("Enabling CC on appliance {}".format(sp.hostname))
        value = [self.sps.index(x) for x in self.sps if x['name'] == sp.hostname]
        response = sp.execute(self.cli_commands[0])
        pattern = r"Common Criteria mode\: (Enabled|Disabled)"
        status = True if (re.search(pattern, response)).group(1) == "Enabled" else False
        if not status:
            sp.execute_with_custom_prompt(self.cli_commands[1], "Do you want to proceed? [y/n]", timeout=5)
            sp.execute("y")
            self.step.genStep("Waiting for appliances to reboot")
            session.waitForAppliancesToReboot([sp])
            self.step.genStep("Wait 45 seconds to reboot ")
            time.sleep(45)
            self.step.genStep("Regain appliance  session")
            sp.close()
            self.spsessions[value[0]] = ApplianceSession(self.sps[value[0]])
            sp_new_session = self.spsessions[value[0]]
            nw_response = sp_new_session.execute(self.cli_commands[0])
            status = True if (re.search(pattern, nw_response)).group(1) == "Enabled" else False
        return status

    def enable_verify_orch_cert(self, enable=True):
        if enable:
            self.step.genStep("Enabling Verify Orchestrator certificate in advanced security settings")
            data = {"verifyOrchestratorCert": True, "verifyPortalCert": True, "enforceCSRFCheck": True,
                    "enforceBinaryCheck": False,
                    "enforceImageCheck": False,
                    "saSettingOptions": [{"key": "Open Shell Access", "value": "open"},
                                         {"key": "Secure Shell Access", "value": "lockdown_ssa"},
                                         {"key": "Disabled Shell Access", "value": "lockdown"}],
                    "shellAccessSetting": "open"}
            postGmsRestSession(GmsRestURL.SECURITY_ADVANCED_SETTINGS, data)
        else:
            self.step.genStep("Disabling Verify Orchestrator certificate in advanced security settings")
            data = {"verifyOrchestratorCert": False, "verifyPortalCert": True, "enforceCSRFCheck": True,
                    "enforceBinaryCheck": False,
                    "enforceImageCheck": False,
                    "saSettingOptions": [{"key": "Open Shell Access", "value": "open"},
                                         {"key": "Secure Shell Access", "value": "lockdown_ssa"},
                                         {"key": "Disabled Shell Access", "value": "lockdown"}],
                    "shellAccessSetting": "open"}
            postGmsRestSession(GmsRestURL.SECURITY_ADVANCED_SETTINGS, data)

    def check_cert_status(self, session, **kwargs):
        """
        Verify the status of the given cert in demoCA/index.txt file
        """
        cn_name = kwargs.get("cn_name")
        end_entity = kwargs.get("end_entity", True)
        pattern = r".*\/CN\={}".format(cn_name)
        session.execute("cd /root/CA_Setup")
        if end_entity:
            self.step.genStep("Verifying certificate status")
            response = session.execute("cat intCA_dir/demoCA/index.txt")
        else:
            response = session.execute("cat demoCA/index.txt")
        result = re.search(pattern, response)
        if result.group(0):
            values = result.group(0).split()
            status = True if values[0] == "V" else False if values[0] == "R" else None
        return status

    def restart_ocsp_responder(self, session):
        self.step.genInfo("Restarting OCSP responders")
        self.stop_ocsp_server(session)
        self.run_ocsp_server(session)
        self.run_ocsp_server(session, ca="intCA.crt", port="8090", dir_name="~/CA_Setup/intCA_dir/demoCA/index.txt")

    def revoke_certificate(self, session, **kwargs):
        """
        To revoke the given cert using openssl
        """
        label = kwargs.get("label")
        end_entity = kwargs.get("end_entity", True)
        cert = kwargs.get("cert", "intCA.crt")
        pattern1 = r"(Revoking Certificate ((\d+)|(\d+\w+))\.)"
        pattern2 = r"Data Base Updated"
        session.execute("cd /root/CA_Setup/intCA_dir")
        if end_entity:
            cmd = "openssl ca -keyfile ../intCA.key -cert ../intCA.crt -revoke {}.pem " \
                  "-config validation.conf".format(label)
        else:
            cmd = "openssl ca -keyfile ../intCA.key -cert ../intCA.crt -revoke {} " \
                  "-config ../root_validation.conf".format(cert)
        response = session.execute(cmd)
        self.step.genInfo("Revoked:\n {}".format(response))
        if re.search(pattern1, response) is not None and re.search(pattern2, response) is not None:
            return True
        else:
            self.step.genInfo("Certificate revocation failed")
            return False

    def check_cert_status_by_ocsp(self, session, **kwargs):
        """
        Check the certificate status by sending OCSP request to the responder
        """
        expected_cert_status = kwargs.get("cert_status", "good")
        client = kwargs.get("client", "wanem")
        label = kwargs.get("label", None)
        end_entity = kwargs.get("end_entity", True)
        pattern1 = r"{}.pem\: {}".format(label, expected_cert_status)
        pattern2 = r"Cert Status: {}".format(expected_cert_status)
        if end_entity:
            cmd = "openssl ocsp -CAfile {} -issuer {} -cert {}.pem -url" \
                  " {} -resp_text -noverify".format(self.ca_certs[1], self.ca_certs[1], label, self.int_ocsp_url)
        else:
            cmd = "openssl ocsp -CAfile {} -url {} -resp_text -issuer {}  " \
                  "-cert {}".format(self.ca_certs[0], self.root_ocsp_url, self.ca_certs[0], self.ca_certs[1])
        if client == "wanem":
            self.step.genInfo("OCSP client is wanem")
        else:
            self.step.genInfo("OCSP client is self")
            session.execute("cd /root/{}/intCA_dir".format(self.ca_dir_names))
        response = session.execute(cmd)
        self.step.genInfo("OCSP Response:\n {}".format(response))
        if re.search(pattern1, response) and re.search(pattern2, response):
            return True
        else:
            return False
