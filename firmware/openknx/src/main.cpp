#include "ClimateControlModule.h"
#include "HeizungsaktorModul.h"
#include "OpenKNX.h"

void setup()
{
    const uint8_t firmwareRevision = 1;

    openknx.init(firmwareRevision);
    openknx.addModule(1, openknxHeizungsaktorModul);
    openknx.addModule(2, openknxClimateControlModule); // OpenKNX-Raumtemperaturregelung
    openknx.setup();
}

void loop()
{
    openknx.loop();
}
