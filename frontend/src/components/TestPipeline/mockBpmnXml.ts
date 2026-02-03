export const bpmnXml = `<?xml version="1.0"?>
<definitions xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" id="_2025092208392" targetNamespace="http://www.bizagi.com/definitions/_2025092208392" xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL">
  <process id="Id_ec2c8339-6316-4a05-b864-d4db69e9cd4e" name="Processo 1">
    <documentation />
    <startEvent id="Id_06025e56-a7da-4a52-9446-f1c157a7ef7e">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#E6FF97" />
            <bizagi:BizagiProperty name="borderColor" value="#62A716" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
            <bizagi:BizagiProperty name="runtimeProperties" value="{}" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <outgoing>Id_dea93efd-5ee6-477f-8fe6-6941f0c8459b</outgoing>
    </startEvent>
    <task id="Id_b59ca672-b101-44b9-b135-aa01b3b4412e" name="Aberto">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#ECEFFF" />
            <bizagi:BizagiProperty name="borderColor" value="#03689A" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_dea93efd-5ee6-477f-8fe6-6941f0c8459b</incoming>
      <outgoing>Id_1683a238-35cb-4a07-b3d8-3ee3e69de66f</outgoing>
    </task>
    <sequenceFlow id="Id_dea93efd-5ee6-477f-8fe6-6941f0c8459b" sourceRef="Id_06025e56-a7da-4a52-9446-f1c157a7ef7e" targetRef="Id_b59ca672-b101-44b9-b135-aa01b3b4412e">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <task id="Id_470e038a-3f3b-46f3-8df7-8292704d9612" name="Avaliação RH">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#ECEFFF" />
            <bizagi:BizagiProperty name="borderColor" value="#03689A" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_1683a238-35cb-4a07-b3d8-3ee3e69de66f</incoming>
      <outgoing>Id_15b7a136-ec9d-41b1-9ce5-f0166e95652f</outgoing>
    </task>
    <sequenceFlow id="Id_1683a238-35cb-4a07-b3d8-3ee3e69de66f" sourceRef="Id_b59ca672-b101-44b9-b135-aa01b3b4412e" targetRef="Id_470e038a-3f3b-46f3-8df7-8292704d9612">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <exclusiveGateway id="Id_a8e08dea-8d9b-4354-842c-c885cd2cdf76" name="Validação do Saldo" gatewayDirection="Diverging">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#FFFFCC" />
            <bizagi:BizagiProperty name="borderColor" value="#A6A61D" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_15b7a136-ec9d-41b1-9ce5-f0166e95652f</incoming>
      <outgoing>Id_67b26670-b234-4681-b448-8ade18040a5b</outgoing>
      <outgoing>Id_cf82486c-d127-44d8-b78b-e83d44e13546</outgoing>
    </exclusiveGateway>
    <sequenceFlow id="Id_15b7a136-ec9d-41b1-9ce5-f0166e95652f" sourceRef="Id_470e038a-3f3b-46f3-8df7-8292704d9612" targetRef="Id_a8e08dea-8d9b-4354-842c-c885cd2cdf76">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <task id="Id_e763355c-5089-4df1-918a-dc150e758943" name="Aprovação Gestor">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#ECEFFF" />
            <bizagi:BizagiProperty name="borderColor" value="#03689A" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_67b26670-b234-4681-b448-8ade18040a5b</incoming>
      <outgoing>Id_2cac1358-5095-4afa-82e4-81e95f182c63</outgoing>
    </task>
    <sequenceFlow id="Id_67b26670-b234-4681-b448-8ade18040a5b" name="Saldo suficiente" sourceRef="Id_a8e08dea-8d9b-4354-842c-c885cd2cdf76" targetRef="Id_e763355c-5089-4df1-918a-dc150e758943">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <sequenceFlow id="Id_cf82486c-d127-44d8-b78b-e83d44e13546" name="Saldo insuficiente" sourceRef="Id_a8e08dea-8d9b-4354-842c-c885cd2cdf76" targetRef="Id_af1316a1-1ca3-4cfe-8015-f685f7c31a0a">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <endEvent id="Id_af1316a1-1ca3-4cfe-8015-f685f7c31a0a">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#EEAAAA" />
            <bizagi:BizagiProperty name="borderColor" value="#990000" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_cf82486c-d127-44d8-b78b-e83d44e13546</incoming>
    </endEvent>
    <exclusiveGateway id="Id_19a7d78b-5000-4cbf-9997-b4a01a3dae51" gatewayDirection="Diverging">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#FFFFCC" />
            <bizagi:BizagiProperty name="borderColor" value="#A6A61D" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_2cac1358-5095-4afa-82e4-81e95f182c63</incoming>
      <outgoing>Id_7e1d339f-c6ca-4051-b180-787a4990097b</outgoing>
      <outgoing>Id_7d8a6874-7012-4a8c-8db5-dea9e2d44955</outgoing>
    </exclusiveGateway>
    <sequenceFlow id="Id_2cac1358-5095-4afa-82e4-81e95f182c63" sourceRef="Id_e763355c-5089-4df1-918a-dc150e758943" targetRef="Id_19a7d78b-5000-4cbf-9997-b4a01a3dae51">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <task id="Id_7a2c5c7f-c1ed-4354-b1b0-0f783891205a" name="Confirmação RH">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#ECEFFF" />
            <bizagi:BizagiProperty name="borderColor" value="#03689A" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_7e1d339f-c6ca-4051-b180-787a4990097b</incoming>
      <outgoing>Id_2599047d-02cc-4d26-9148-5c37aac2a1b8</outgoing>
    </task>
    <sequenceFlow id="Id_7e1d339f-c6ca-4051-b180-787a4990097b" name="OK" sourceRef="Id_19a7d78b-5000-4cbf-9997-b4a01a3dae51" targetRef="Id_7a2c5c7f-c1ed-4354-b1b0-0f783891205a">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <sequenceFlow id="Id_7d8a6874-7012-4a8c-8db5-dea9e2d44955" name="NOK" sourceRef="Id_19a7d78b-5000-4cbf-9997-b4a01a3dae51" targetRef="Id_fc3d922f-ea5f-4df2-b082-75e80fcf70c5">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <endEvent id="Id_fc3d922f-ea5f-4df2-b082-75e80fcf70c5">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#EEAAAA" />
            <bizagi:BizagiProperty name="borderColor" value="#990000" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_7d8a6874-7012-4a8c-8db5-dea9e2d44955</incoming>
    </endEvent>
    <exclusiveGateway id="Id_6311c9d8-b9c2-4d42-b1b6-f13cb058e6a8" gatewayDirection="Diverging">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#FFFFCC" />
            <bizagi:BizagiProperty name="borderColor" value="#A6A61D" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_2599047d-02cc-4d26-9148-5c37aac2a1b8</incoming>
      <outgoing>Id_25dcfcab-da9c-484a-8318-59e5a2f161a3</outgoing>
      <outgoing>Id_949ae05f-fec4-4b3a-82ed-9ac06a1d5006</outgoing>
    </exclusiveGateway>
    <sequenceFlow id="Id_2599047d-02cc-4d26-9148-5c37aac2a1b8" sourceRef="Id_7a2c5c7f-c1ed-4354-b1b0-0f783891205a" targetRef="Id_6311c9d8-b9c2-4d42-b1b6-f13cb058e6a8">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <task id="Id_90c8e74b-3fbc-48d8-bade-df23a930e6b2" name="Férias aprovada">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#ECEFFF" />
            <bizagi:BizagiProperty name="borderColor" value="#03689A" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_25dcfcab-da9c-484a-8318-59e5a2f161a3</incoming>
      <outgoing>Id_2ba08f1c-3b5e-4662-bc0b-750bdbc08fcf</outgoing>
    </task>
    <sequenceFlow id="Id_25dcfcab-da9c-484a-8318-59e5a2f161a3" name="Aprovado" sourceRef="Id_6311c9d8-b9c2-4d42-b1b6-f13cb058e6a8" targetRef="Id_90c8e74b-3fbc-48d8-bade-df23a930e6b2">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <endEvent id="Id_ae395491-4e01-41c8-b650-81fb0aa7d176">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#EEAAAA" />
            <bizagi:BizagiProperty name="borderColor" value="#990000" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_2ba08f1c-3b5e-4662-bc0b-750bdbc08fcf</incoming>
    </endEvent>
    <sequenceFlow id="Id_2ba08f1c-3b5e-4662-bc0b-750bdbc08fcf" sourceRef="Id_90c8e74b-3fbc-48d8-bade-df23a930e6b2" targetRef="Id_ae395491-4e01-41c8-b650-81fb0aa7d176">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <task id="Id_080dc8a0-bcb2-4063-a6c1-29e9a9cd27a3" name="Férias negada">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#ECEFFF" />
            <bizagi:BizagiProperty name="borderColor" value="#03689A" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_949ae05f-fec4-4b3a-82ed-9ac06a1d5006</incoming>
      <outgoing>Id_065d0abb-90a3-4a12-aa4f-8379cf4e14fc</outgoing>
    </task>
    <sequenceFlow id="Id_949ae05f-fec4-4b3a-82ed-9ac06a1d5006" name="Negado" sourceRef="Id_6311c9d8-b9c2-4d42-b1b6-f13cb058e6a8" targetRef="Id_080dc8a0-bcb2-4063-a6c1-29e9a9cd27a3">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
    <endEvent id="Id_1ed14891-e9e5-4ee2-b893-cd645ed75fbd">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="#EEAAAA" />
            <bizagi:BizagiProperty name="borderColor" value="#990000" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
      <incoming>Id_065d0abb-90a3-4a12-aa4f-8379cf4e14fc</incoming>
    </endEvent>
    <sequenceFlow id="Id_065d0abb-90a3-4a12-aa4f-8379cf4e14fc" sourceRef="Id_080dc8a0-bcb2-4063-a6c1-29e9a9cd27a3" targetRef="Id_1ed14891-e9e5-4ee2-b893-cd645ed75fbd">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </sequenceFlow>
  </process>
  <collaboration id="Id_8eed8db2-9bcc-4b19-8163-61876d9c8e4c" name="Diagrama 1">
    <participant id="Id_e3fafd64-683e-4821-97be-06966d779e08" name="Processo 1" processRef="Id_ec2c8339-6316-4a05-b864-d4db69e9cd4e">
      <extensionElements>
        <bizagi:BizagiExtensions xmlns:bizagi="http://www.bizagi.com/bpmn20">
          <bizagi:BizagiProperties>
            <bizagi:BizagiProperty name="bgColor" value="White" />
            <bizagi:BizagiProperty name="borderColor" value="Black" />
            <bizagi:BizagiProperty name="textColor" value="Black" />
            <bizagi:BizagiProperty name="textBackgroundColor" value="Transparent" />
            <bizagi:BizagiProperty name="textDirection" value="" />
          </bizagi:BizagiProperties>
        </bizagi:BizagiExtensions>
      </extensionElements>
    </participant>
  </collaboration>
  <BPMNDiagram id="Diagram_c4acfed7-36bd-4dc4-8760-af7b158f0497" xmlns="http://www.omg.org/spec/BPMN/20100524/DI">
    <BPMNPlane id="DiagramElement_01321d39-34a4-4dd2-b6cf-f1fb7293d80a" bpmnElement="Id_8eed8db2-9bcc-4b19-8163-61876d9c8e4c">
      <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      <BPMNShape id="DiagramElement_6d867993-97bd-445a-8a23-2b7534f8439d" bpmnElement="Id_57bb088d-9a6a-4a44-a074-59892f01f07b" isHorizontal="true">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="30" y="30" width="0" height="0" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_da3d9464-bb05-47b6-8ef2-ca0064f19899" labelStyle="Style_7b634dac-74d4-4728-a876-de5bc1812bac">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="0" height="0" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNShape id="DiagramElement_5b856343-a18b-4662-ac9e-31220ef4e50a" bpmnElement="Id_e3fafd64-683e-4821-97be-06966d779e08" isHorizontal="true">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="51" y="30" width="1309" height="350" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_d16c6ed1-512d-4aff-a2e8-6219b51bfacd" labelStyle="Style_921cdd95-fe7c-4fd2-8309-8afba9477abc">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="51" y="30" width="0" height="0" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNShape id="DiagramElement_9486a1fe-f8f4-473c-bbc8-4099befc6a15" bpmnElement="Id_06025e56-a7da-4a52-9446-f1c157a7ef7e">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="138" y="163" width="30" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNShape id="DiagramElement_3363d983-f99c-4059-9776-1ce7cad63302" bpmnElement="Id_b59ca672-b101-44b9-b135-aa01b3b4412e">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="218" y="148" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_2a66de15-8d20-492e-817c-db4bec724939" labelStyle="Style_eb526973-c020-4b19-bbcc-6c27b6c5abc1">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_f0b7674b-ed2b-4ab7-b757-90b3d7f918e8" bpmnElement="Id_dea93efd-5ee6-477f-8fe6-6941f0c8459b">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="168" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="218" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
      <BPMNShape id="DiagramElement_96eabf79-5d46-4aed-870d-a47eef10c576" bpmnElement="Id_470e038a-3f3b-46f3-8df7-8292704d9612">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="358" y="148" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_fb630fe3-828f-490e-a136-a8e9f1999f8a" labelStyle="Style_e137faaa-4c6b-4cff-b43e-d476bb0e5689">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_aaac8099-0009-4e79-a68c-a34a2d4a2b8f" bpmnElement="Id_1683a238-35cb-4a07-b3d8-3ee3e69de66f">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="308" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="358" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
      <BPMNShape id="DiagramElement_6d7211c4-bbc7-40cb-a157-67fe9c9a4aee" bpmnElement="Id_a8e08dea-8d9b-4354-842c-c885cd2cdf76">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="498" y="158" width="40" height="40" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_6f3eeb5e-3de2-4421-be52-f4e7986e5e27" labelStyle="Style_e0c5bb33-6643-4918-b2d1-81f7c792bf60">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="466" y="138" width="110" height="32" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_326592ec-50cd-4703-876a-c38dbb42de7e" bpmnElement="Id_15b7a136-ec9d-41b1-9ce5-f0166e95652f">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="448" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="498" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
      <BPMNShape id="DiagramElement_7b9e5746-2a2f-44de-ba2e-381279228040" bpmnElement="Id_e763355c-5089-4df1-918a-dc150e758943">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="659" y="148" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_0e974350-892b-4946-94a9-b106e877eeb4" labelStyle="Style_cace52e4-645e-4791-91f5-f8f7ab11e4bd">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_ac260a86-f994-4369-82ee-e8b47137953d" bpmnElement="Id_67b26670-b234-4681-b448-8ade18040a5b">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="538" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="659" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <BPMNLabel id="DiagramElement_4b8eaa3e-eaa1-4e2e-ac97-c323edeea9c1" labelStyle="Style_eb46e5ea-5713-471d-babf-8050018ae2f3">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="553.5" y="155" width="90" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNEdge>
      <BPMNEdge id="DiagramElement_a53f65c1-808a-42c8-8249-6ece7754d5a4" bpmnElement="Id_cf82486c-d127-44d8-b78b-e83d44e13546">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="518" y="198" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="518" y="273" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <BPMNLabel id="DiagramElement_6005b5ef-54ae-4e00-9a97-b6d562ec5421" labelStyle="Style_c92ca116-736a-4107-a46b-70f1c5a5a705">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="463" y="225" width="109" height="23" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNEdge>
      <BPMNShape id="DiagramElement_e669d8d3-be94-429e-ba47-3321896595d2" bpmnElement="Id_af1316a1-1ca3-4cfe-8015-f685f7c31a0a">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="503" y="273" width="30" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNShape id="DiagramElement_3aefd452-616f-457c-9f91-56c1464b1cb1" bpmnElement="Id_19a7d78b-5000-4cbf-9997-b4a01a3dae51">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="799" y="158" width="40" height="40" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNEdge id="DiagramElement_03f48254-3f46-4ede-97bd-481b5f627f4e" bpmnElement="Id_2cac1358-5095-4afa-82e4-81e95f182c63">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="749" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="799" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
      <BPMNShape id="DiagramElement_f049572e-a6ea-48b1-9d1d-c4cebb23d1f2" bpmnElement="Id_7a2c5c7f-c1ed-4354-b1b0-0f783891205a">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="888" y="147" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_b8f977b0-7ff2-4351-af66-1c38d21d4aa1" labelStyle="Style_98abf463-b692-4b70-bc85-4022a02d51ba">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_af234d89-151a-4c8d-abb1-3c2014711564" bpmnElement="Id_7e1d339f-c6ca-4051-b180-787a4990097b">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="839" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="864" y="178" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="864" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="888" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <BPMNLabel id="DiagramElement_b7b93dee-ba57-47dc-bd66-7fefee99d556" labelStyle="Style_b749480c-ddb7-4bb0-a607-53693856462a">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="807" y="155" width="90" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNEdge>
      <BPMNEdge id="DiagramElement_3832f0bb-a0a0-49bd-bd26-7a8ed56e45bd" bpmnElement="Id_7d8a6874-7012-4a8c-8db5-dea9e2d44955">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="819" y="198" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="819" y="273" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <BPMNLabel id="DiagramElement_bf3c0e5c-63f9-43b7-a742-a1b6f5e81393" labelStyle="Style_cea072ae-afb2-4f77-9e33-defc0170b63e">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="797" y="214" width="90" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNEdge>
      <BPMNShape id="DiagramElement_9af7779b-9ad7-4b27-a89a-abe676167321" bpmnElement="Id_fc3d922f-ea5f-4df2-b082-75e80fcf70c5">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="804" y="273" width="30" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNShape id="DiagramElement_72a74eae-abb1-46c6-bedc-71f27bcb0314" bpmnElement="Id_6311c9d8-b9c2-4d42-b1b6-f13cb058e6a8">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="1028" y="157" width="40" height="40" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNEdge id="DiagramElement_ff50a177-a5bc-44be-8f0e-baff80d4f410" bpmnElement="Id_2599047d-02cc-4d26-9148-5c37aac2a1b8">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="978" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1028" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
      <BPMNShape id="DiagramElement_ba4c6f33-7831-4a06-80e0-16188cf9c8fb" bpmnElement="Id_90c8e74b-3fbc-48d8-bade-df23a930e6b2">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="1143" y="147" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_46f444ef-5e46-4fb1-9298-ae387e0d710f" labelStyle="Style_5608db49-1d05-4a1d-9eba-0d975e3e6f43">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_cdc852b9-c85a-4499-9858-2696d28bb2d9" bpmnElement="Id_25dcfcab-da9c-484a-8318-59e5a2f161a3">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1068" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1143" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <BPMNLabel id="DiagramElement_2f64e818-7d1a-4e4f-8115-3520d4d8e08f" labelStyle="Style_ae5e820a-f83c-4ee1-a54e-e427845f0548">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="1052" y="163" width="90" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNEdge>
      <BPMNShape id="DiagramElement_16a73164-c3c8-4dc2-b6ea-f670c0ebc1da" bpmnElement="Id_ae395491-4e01-41c8-b650-81fb0aa7d176">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="1283" y="162" width="30" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNEdge id="DiagramElement_1d708ab4-6f3d-4dcf-9c40-fa22fcd0b967" bpmnElement="Id_2ba08f1c-3b5e-4662-bc0b-750bdbc08fcf">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1233" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1283" y="177" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
      <BPMNShape id="DiagramElement_ca19633b-b1ec-47ef-8c38-a45ad5aec975" bpmnElement="Id_080dc8a0-bcb2-4063-a6c1-29e9a9cd27a3">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="1143" y="258" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        <BPMNLabel id="DiagramElement_66476a2c-37ea-40a0-a1d3-ce5174bf1f73" labelStyle="Style_4182b7b6-a072-4c67-96c9-be48cab64421">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="0" y="0" width="90" height="60" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNShape>
      <BPMNEdge id="DiagramElement_ca1d1883-cd3f-4dd3-95ca-b95f12ed3b25" bpmnElement="Id_949ae05f-fec4-4b3a-82ed-9ac06a1d5006">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1048" y="197" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1048" y="288" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1143" y="288" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <BPMNLabel id="DiagramElement_9c777106-1fc7-4858-976c-d9b3b3b5bbee" labelStyle="Style_d844653f-e3df-4b6f-8bd1-7b983b9afb85">
          <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
          <Bounds x="989.5" y="232" width="90" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
        </BPMNLabel>
      </BPMNEdge>
      <BPMNShape id="DiagramElement_1853aeb3-96ea-4d3e-8486-179aabe6b103" bpmnElement="Id_1ed14891-e9e5-4ee2-b893-cd645ed75fbd">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <Bounds x="1283" y="273" width="30" height="30" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
      </BPMNShape>
      <BPMNEdge id="DiagramElement_2559d70f-370f-46d0-b6fa-e733c56ba412" bpmnElement="Id_065d0abb-90a3-4a12-aa4f-8379cf4e14fc">
        <extension xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1233" y="288" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
        <waypoint x="1283" y="288" xmlns="http://www.omg.org/spec/DD/20100524/DI" />
      </BPMNEdge>
    </BPMNPlane>
    <BPMNLabelStyle id="Style_7b634dac-74d4-4728-a876-de5bc1812bac">
      <Font name="Segoe UI" size="10" isBold="true" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_921cdd95-fe7c-4fd2-8309-8afba9477abc">
      <Font name="Segoe UI" size="10" isBold="true" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_eb526973-c020-4b19-bbcc-6c27b6c5abc1">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_e137faaa-4c6b-4cff-b43e-d476bb0e5689">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_e0c5bb33-6643-4918-b2d1-81f7c792bf60">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_cace52e4-645e-4791-91f5-f8f7ab11e4bd">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_eb46e5ea-5713-471d-babf-8050018ae2f3">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_c92ca116-736a-4107-a46b-70f1c5a5a705">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_98abf463-b692-4b70-bc85-4022a02d51ba">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_b749480c-ddb7-4bb0-a607-53693856462a">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_cea072ae-afb2-4f77-9e33-defc0170b63e">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_5608db49-1d05-4a1d-9eba-0d975e3e6f43">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_ae5e820a-f83c-4ee1-a54e-e427845f0548">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_4182b7b6-a072-4c67-96c9-be48cab64421">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
    <BPMNLabelStyle id="Style_d844653f-e3df-4b6f-8bd1-7b983b9afb85">
      <Font name="Segoe UI" size="8" isBold="false" isItalic="false" isUnderline="false" isStrikeThrough="false" xmlns="http://www.omg.org/spec/DD/20100524/DC" />
    </BPMNLabelStyle>
  </BPMNDiagram>
</definitions>
`;
