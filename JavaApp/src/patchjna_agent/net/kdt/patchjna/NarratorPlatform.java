package net.kdt.patchjna;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.lang.instrument.IllegalClassFormatException;

/**
 * Redirects Mojang's narrator platform detection to the unsupported-platform
 * (silent) backend on iOS.
 *
 * Amethyst keeps the real versioned com.mojang:text2speech jar on the game
 * classpath so mods and Mixins can target the real API. This class rewrites the
 * "os.name" constant in com.mojang.text2speech.Narrator and OperatingSystem to
 * "amethyst.narrator.os", which the agent sets to "iOS". The classes then select
 * their built-in dummy narrator instead of a desktop backend that needs
 * libraries iOS does not have (flite, SAPI, NSSpeechSynthesizer).
 *
 * Adapted from maplehe8/iosipacompile (fix mentioned in Amethyst-iOS issue #304).
 */
final class NarratorPlatform {
    static final String OS_PROPERTY = "amethyst.narrator.os";

    static byte[] useIOS(byte[] bytecode) throws IllegalClassFormatException {
        DataInputStream in = new DataInputStream(new ByteArrayInputStream(bytecode));
        try {
            in.skipBytes(8); // Classfile magic and version
            int count = in.readUnsignedShort();
            for (int index = 1; index < count; index++) {
                int tag = in.readUnsignedByte();
                switch (tag) {
                    case 1: // CONSTANT_Utf8
                        int start = bytecode.length - in.available();
                        if ("os.name".equals(in.readUTF())) {
                            ByteArrayOutputStream out = new ByteArrayOutputStream(bytecode.length + OS_PROPERTY.length());
                            out.write(bytecode, 0, start);
                            new DataOutputStream(out).writeUTF(OS_PROPERTY);
                            out.write(bytecode, bytecode.length - in.available(), in.available());
                            return out.toByteArray();
                        }
                        break;
                    case 5: case 6: // Long and double occupy two constant pool entries.
                        in.skipBytes(8);
                        index++;
                        break;
                    case 3: case 4: case 9: case 10: case 11: case 12: case 17: case 18:
                        in.skipBytes(4);
                        break;
                    case 7: case 8: case 16: case 19: case 20:
                        in.skipBytes(2);
                        break;
                    case 15:
                        in.skipBytes(3);
                        break;
                    default:
                        throw new IllegalClassFormatException("Unknown constant pool tag " + tag);
                }
            }
            return null; // No platform check in this version of the class.
        } catch (IOException e) {
            throw new IllegalClassFormatException(e.toString());
        }
    }
}
