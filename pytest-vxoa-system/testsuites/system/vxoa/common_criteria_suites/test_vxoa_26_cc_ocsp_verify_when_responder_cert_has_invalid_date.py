import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *


pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_26_cc_ocsp_verify_when_responder_cert_has_invalid_date
]
class test_vxoa_26_cc_ocsp_verify_when_responder_cert_has_invalid_date(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74360
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- OCSP
    Supported version: 9.4.x
    Description: To verify OCSP signing extended key usage absent in responder certificate
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. In the validation.cnf file do not add the “OCSP Signing” extension when signing the responder certificate
        4. Start the OCSP responder with a certificate has invalid date.
        5. Upload the end entity certificate.
        6. Check if the UI allows upload of the certificate.

    Expected Result:
        Orchestrator should allow the upload of the certificate when the responder is not present. It does fail-safe.
    """

    def init(self):
        self.nw_label = "TC26_" + self.default_labels[0]
        self.nw_cn = "TC26_" + self.default_cn[0]
        self.conf_file = "tc26_validation.conf"
        self.int_ocsp_commands = ["faketime \'2021-12-24 08:15:42\' /bin/bash -c \'openssl req -new -nodes -out "
                                  "tc26_ocspSigning.csr -keyout tc26_ocspSigning.key\'",
                                  "faketime \'2021-12-24 08:15:42\' /bin/bash -c \'openssl ca -keyfile ../intCA.key "
                                  "-cert ../intCA.crt -in tc26_ocspSigning.csr -out "
                                  "tc26_ocspSigning.crt -extensions v3_ocsp -config tc26_validation.conf\'"]

    def test_vxoa_26_cc_ocsp_verify_when_responder_cert_has_invalid_date(self):
        self.stop_ocsp_server(self.tg_ses[0])
        self.step.genStep("Creating validation conf without extended Key usage")
        data = """
                        [ ca ]
                        default_ca = ca_default

                        [ ca_default ]
                        dir = ./demoCA
                        certs = \$dir
                        new_certs_dir = \$dir/newcerts
                        database = \$dir/index.txt
                        serial = \$dir/serial
                        RANDFILE = \$dir/ca.db.rand
                        default_days = 365
                        default_crl_days = 30
                        default_md = sha256
                        preserve = yes
                        email_in_dn = no
                        policy = generic_policy

                        [ generic_policy ]
                        countryName = optional
                        stateOrProvinceName = optional
                        localityName = optional
                        organizationName = optional
                        organizationalUnitName = optional
                        commonName = optional
                        emailAddress = optional

                        [v3_ocsp]
                        basicConstraints = CA:FALSE
                        keyUsage = nonRepudiation, digitalSignature, keyEncipherment
                        extendedKeyUsage = OCSPSigning

                        [v3_end_ent]
                        extendedKeyUsage = serverAuth, clientAuth, codeSigning, OCSPSigning
                        keyUsage = critical, digitalSignature, keyEncipherment
                        subjectAltName = IP:{}
                        subjectKeyIdentifier=hash
                        authorityKeyIdentifier=keyid,issuer
                        authorityInfoAccess = OCSP;URI:{}
                        """.format(self.gms_ip, ("http://" + lab_credentials.get('ip_2199') + ":8090"))
        self.tg_ses[0].execute("cd /root/CA_Setup/intCA_dir")
        self.tg_ses[0].execute("echo -e \"{}\" > {}".format(data, self.conf_file))
        self.tg_ses[0].execute("sed -i \"s/ //g\" {}".format(self.conf_file))
        self.step.genStep("Generate OCSP signing certificate without extension \"OCSP signing\"")
        self.step.genInfo("***************************************************************************")
        self.step.genInfo("**\t \t Creating intermediate OCSP server with invalid date \t \t**")
        self.step.genInfo("***************************************************************************")
        self.tg_ses[0].execute_with_custom_prompt(self.int_ocsp_commands[0],
                                                  "Country Name (2 letter code) [AU]:", timeout=5)
        self.tg_ses[0].execute_with_custom_prompt('US', "State or Province Name (full name) [Some\-State]:",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt('WD', "Locality Name \(eg\, city\) \[\]:", timeout=5)
        self.tg_ses[0].execute_with_custom_prompt('SJ', "Organization Name \(eg\, company\) "
                                                        "[Internet Widgits Pty Ltd]:", timeout=5)
        self.tg_ses[0].execute_with_custom_prompt("HPE Inc", "Organizational Unit Name \(eg\, section\) \[\]:",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt("Ecorg", "Common Name \(e\.g\. server FQDN or YOUR name\) \[\]:",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt("SQA_AUTO8_Automation_TC26_int_CN_intOCSP", "Email Address \[\]:",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt(lab_credentials.get('pki_email'), " A challenge password \[\]:",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt("", "An optional company name \[\]:")
        self.tg_ses[0].execute_with_custom_prompt("", "{}#".format(self.ca_dir_names), timeout=5)
        self.tg_ses[0].execute_with_custom_prompt(self.int_ocsp_commands[1], "Sign the certificate? \[y\/n\]:",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt("y", "1 out of 1 certificate requests certified, commit? \[y\/n\]",
                                                  timeout=5)
        self.tg_ses[0].execute_with_custom_prompt("y", " {}]#".format(self.ca_dir_names), timeout=5)
        self.step.genInfo("Generated OCSP signing key and cert.")
        self.step.genInfo("Reconnecting to TGs")
        clearAllTgInfos(self.tgs_info)
        self.tgs_info = createSpecificTgInfos(self.tg_names, 'full')
        self.tg_ses.clear()
        for tg in self.tgs_info:
            self.tg_ses.append(tg['tgsess'])
        self.tg_ses[0].execute("cd {}".format(self.ca_dir_names))
        self.run_ocsp_server(self.tg_ses[0])
        self.run_ocsp_server(self.tg_ses[0], ca="intCA.crt", port="8090",
                             dir_name="~/CA_Setup/intCA_dir/demoCA/index.txt", cert="tc26_ocspSigning.crt",
                             key="tc26_ocspSigning.key")
        assert_true(self.verify_ocsp_server_status(self.tg_ses[0], self.ocsp_ports), "Unable to start OCSP server")
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.step.genStep("Uploading end-entity cert when OCSP responder cert is expired")
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname,
                                 conf_file=self.conf_file)

    def tearDown(self):
        try:
            self.step.genStep("Resuming OCSP responder with extended key usage")
            self.stop_ocsp_server(self.tg_ses[0])
            self.run_ocsp_server(self.tg_ses[0])
            self.run_ocsp_server(self.tg_ses[0], ca="intCA.crt", port="8090",
                                 dir_name="~/CA_Setup/intCA_dir/demoCA/index.txt")
            self.step.genInfo("TESTCASE[26] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
