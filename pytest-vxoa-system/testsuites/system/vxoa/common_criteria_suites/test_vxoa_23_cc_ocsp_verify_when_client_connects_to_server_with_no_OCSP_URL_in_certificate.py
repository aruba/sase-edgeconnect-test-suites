import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *


pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_23_cc_ocsp_verify_when_client_connects_to_server_with_no_OCSP_URL_in_certificate
]
class test_vxoa_23_cc_ocsp_verify_when_client_connects_to_server_with_no_OCSP_URL_in_certificate\
            (common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74357
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- OCSP
    Supported version: 9.4.x
    Description: To verify when client connects to server with no OCSP URLs in certificate
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Generate new CSR for the appliance.
        4. In the validation.cnf file do not specify any URL to reach the ocsp responder.
        5. Upload the end entity certificate.
        7. Check if the UI allows upload of the certificate.
    Expected Result:
        Orchestrator should allow the upload of the certificate when the responder is not present. It does fail-safe.
    """

    def init(self):
        self.nw_label = "TC23_" + self.default_labels[0]
        self.nw_cn = "TC23_" + self.default_cn[0]
        self.conf_file = "tc23_validation.conf"

    def test_vxoa_23_cc_ocsp_verify_when_client_connects_to_server_with_no_OCSP_URL_in_certificate(self):
        # gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password="<set-gms-root-password>")
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.step.genStep("Generate validation.conf without OCSP URL")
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

                [v3_end_ent]
                extendedKeyUsage = serverAuth, clientAuth, codeSigning, OCSPSigning
                keyUsage = critical, digitalSignature, keyEncipherment
                subjectAltName = IP:{}
                subjectKeyIdentifier=hash
                authorityKeyIdentifier=keyid,issuer
                """.format(self.gms_ip)
        self.tg_ses[0].execute("cd /root/CA_Setup/intCA_dir")
        self.tg_ses[0].execute("echo -e \"{}\" > {}".format(data, self.conf_file))
        self.tg_ses[0].execute("sed -i \"s/ //g\" {}".format(self.conf_file))
        self.step.genStep("Uploading end-entity cert without OCSP URL should be allowed")
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname,
                                 conf_file=self.conf_file)
        # assert_true(self.check_cert_status(self.tg_ses[0], cn_name=self.nw_cn), "Valid cert status verification failed "
        #                                                                         "for {}".format(self.nw_cn))
        # self.copy_signed_certs_to_gms(self.tg_ses[0], label=self.nw_label)
        # self.step.genStep("Making OCSP responder unreachable by stopping OCSP")
        # self.stop_ocsp_server(self.tg_ses[0])
        # self.upload_signed_end_entity(self.tg_ses[0], nepk=self.nepk_list[0], label=self.nw_label)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[23] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

            "OCSP responders in server's chain is not reachable"
