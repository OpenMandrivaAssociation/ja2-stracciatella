Name:           ja2-stracciatella
Version:	0.22.1
Release:	1
Summary:        Jagged Alliance 2 Stracciatella
License:        MIT
Group:          Games/Other
Url:            https://ja2-stracciatella.github.io/
Source0:	https://github.com/ja2-stracciatella/ja2-stracciatella/archive/v%{version}.tar.gz
# magic_enum 0.8.2, header only. https://github.com/Neargye/magic_enum
Source1:	magic_enum-0.8.2.zip
# Lua 5.3.6. The game embeds this version. https://www.lua.org/ftp/lua-5.3.6.tar.gz
Source2:	lua-5.3.6.tar.gz
# Sol2 3.5.0 headers. https://github.com/ThePhD/sol2
Source3:	sol2-3.5.0.zip
# string_theory 3.9. https://github.com/zrax/string_theory
Source4:	string_theory-3.9.tar.gz
# miniaudio 0.11.9, including extras/stb_vorbis.c.
Source5:	miniaudio-0.11.9.zip
# Recreate after a version bump: cargo vendor --locked, then tar the vendor directory.
Source6:	ja2-stracciatella-0.22.1-cargo-vendor.tar.xz
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  cmake(RapidJSON)
BuildRequires:  cmake
BuildRequires:  cargo
BuildRequires:  fltk-fluid
BuildRequires:  fltk-devel
BuildRequires:  boost-devel
BuildRequires:  make

%description
The goal of the project was to make
Jagged Alliance 2 available on a wide
range of platforms,
improve its stability,
fix bugs and provide a stable
platform for mod development

Edit the ~/.ja2/ja2.ini and set
parameter data_dir to point on the
directory where the original
game was installed.

If you installed not English version of
the original game, but one of the localized varieties,
you need to start the game with the appropriate
parameter, e.g. ja2 -resversion ITALIAN.

%files
%doc *.txt *.md
%{_bindir}/ja2
%{_bindir}/ja2-launcher
%{_bindir}/ja2-resource-pack
#% {_libdir}/libstracciatella.so
%{_datadir}/ja2
%{_mandir}/man6/ja2.6.*
%{_datadir}/applications/%{name}.desktop
%{_iconsdir}/hicolor/*/apps/%{name}.svg
#---------------------------------------------------------

%prep
%autosetup -p1
rm -rf dependencies/lib-gtest
rm -rf dependencies/lib-boost
rm -rf dependencies/lib-SDL*

# Builders have no network. Point the external projects at the lookaside archives.
sed -i 's|https://github.com/Neargye/magic_enum/archive/v0.8.2.zip|%{_sourcedir}/magic_enum-0.8.2.zip|' dependencies/lib-magic_enum/getter/CMakeLists.txt.in
sed -i 's|https://www.lua.org/ftp/lua-5.3.6.tar.gz|%{_sourcedir}/lua-5.3.6.tar.gz|' dependencies/lib-lua/getter/CMakeLists.txt.in
sed -i 's|https://github.com/ThePhD/sol2/archive/v3.5.0.zip|%{_sourcedir}/sol2-3.5.0.zip|' dependencies/lib-sol2/getter/CMakeLists.txt.in
sed -i 's|https://github.com/zrax/string_theory/archive/3.9.tar.gz|%{_sourcedir}/string_theory-3.9.tar.gz|' dependencies/lib-string_theory/builder/CMakeLists.txt.in
sed -i 's|https://github.com/mackron/miniaudio/archive/4dfe7c4c31df46e78d9a1cc0d2d6f1aef5a5d58c.zip|%{_sourcedir}/miniaudio-0.11.9.zip|' dependencies/lib-miniaudio/getter/CMakeLists.txt.in

mkdir -p rust/.cargo
tar -xf %{SOURCE6} -C rust
cat > rust/.cargo/config.toml << EOF
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "$PWD/rust/vendor"
EOF

%build
# cargo must not try to reach crates.io.
export CARGO_NET_OFFLINE=true
mkdir build
pushd build
cmake -DINSTALL_LIB_DIR=%{_libdir} \
	-DCMAKE_INSTALL_PREFIX:PATH=/usr \
	-DBUILD_STATIC_LIBS:BOOL=ON \
	-DLOCAL_GTEST_LIB=OFF \
	-DWITH_UNITTESTS=OFF \
	-DLOCAL_RAPIDJSON_LIB=ON \
	-DEXTRA_DATA_DIR=%{_datadir}/ja2 ../

%make_build

%install
%make_install -C build
find %{buildroot} -size 0 -delete
chmod 0755 %{buildroot}%{_bindir}/ja2
