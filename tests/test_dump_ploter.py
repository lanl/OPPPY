#!/usr/bin/env pyton
# ---------------------------*-python-*----------------------------------------#
# file   test_dump_ploter.py
# author mathew cleveland
# date   February 2019
# note   Copyright (C) 2019, Los Alamos National Security, LLC.
#        All rights reserved.
# -----------------------------------------------------------------------------#
import contextlib
import io
import sys

import matplotlib.pyplot as PyPlot
import numpy as np

sys.path.append('..')

import os

dir_path = os.path.dirname(os.path.realpath(__file__))+"/"

import unittest

from opppy.dump_utils import (
    extract_series_2d,
    extract_series_2d_slice,
    extract_series_line,
    extract_series_point,
)
from opppy.plot_dump_dictionary import (
    plot_1d_dump_dictionary,
    plot_2d_dump_dictionary,
    plot_2d_series_dictionary,
    plot_3d_dump_dictionary,
    plot_line_series_dictionary,
    series_pair,
)


class test_opppy_dump_utils(unittest.TestCase):

    def test_1d_dump_ploter(self):
        '''
        Thest the three different point value extraction functions
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        # initialize my test dump parser
        dump_parser = my_test_opppy_dump_parser()

        filename = dir_path+"example_dump.txt"
        # extract all data from the example dump file
        data = dump_parser.build_data_dictionary(filename)

        my_dumps = [data]
        names = [filename]

        dump_1d_ploter = plot_1d_dump_dictionary()

        plot_string = '-x cell_id -y temperature'
        args = dump_1d_ploter.parse_input_string(plot_string)

        print("Is data available", dump_1d_ploter.is_data_available(args, data))

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_1d_ploter.plot_1d(args, my_dumps, names)

        # extract all data from the other example dump file
        filename = dir_path+"example_dump2.txt"
        names.append(filename)
        my_dumps.append(dump_parser.build_data_dictionary(filename))
        filename = dir_path+"example_dump3.txt"
        names.append(filename)
        my_dumps.append(dump_parser.build_data_dictionary(filename))

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_1d_ploter.plot_1d(args, my_dumps, names)

    def test_2d_dump_ploter(self):
        '''
        Thest the three different point value extraction functions
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        # initialize my test dump parser
        dump_parser = my_test_opppy_dump_parser()

        filename = dir_path+"example_dump.txt"
        # extract all data from the example dump file
        data = dump_parser.build_data_dictionary(filename)

        dump_2d_ploter = plot_2d_dump_dictionary()

        # using interpolate
        plot_string = '-x x -y y -d temperature'
        args = dump_2d_ploter.parse_input_string(plot_string)

        print("Is data available", dump_2d_ploter.is_data_available(args, data))

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using polygon patches
        plot_string = '-x x -y y -d temperature -v xy_verts -sm'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using polygon patches with contour lines
        plot_string = '-x x -y y -d temperature -v xy_verts -sm -cl'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using polygon patches with contour lines and set contour levels
        plot_string = '-x x -y y -d temperature -v xy_verts -sm -cl -clev 10.0 12.0 12.5 13.0'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using contour lines
        plot_string = '-x x -y y -d temperature -cl'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using contour lines with contour levels
        plot_string = '-x x -y y -d temperature -cl -clev 10.0 12.0 12.5 13.0'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using contour map
        plot_string = '-x x -y y -d temperature -cm'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)

        # using contour map with contour levels
        plot_string = '-x x -y y -d temperature -cm -clev 10.0 12.0 12.5 13.0'
        args = dump_2d_ploter.parse_input_string(plot_string)

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_2d_ploter.plot_2d(args, data)




    def test_3d_dump_ploter(self):
        '''
        Thest the three different point value extraction functions
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        # initialize my test dump parser
        dump_parser = my_test_opppy_dump_parser()

        filename = dir_path+"example_dump.txt"
        # extract all data from the example dump file
        data = dump_parser.build_data_dictionary(filename)

        dump_3d_ploter = plot_3d_dump_dictionary()

        plot_string = '-x z -y y -z x -zs 5 -d temperature -ls'
        args = dump_3d_ploter.parse_input_string(plot_string)

        print("Is data available", dump_3d_ploter.is_data_available(args, data))

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_3d_ploter.plot_3d_slice(args, data)

    def test_point_series_plot(self):
        '''
        This test the ability to plot series data using the dump_1d_ploter
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        # initialize my test dump parser
        dump_parser = my_test_opppy_dump_parser()
        filename = dir_path+"example_dump.txt"
        names = [filename]
        # extract all data from the example dump file
        data = [dump_parser.build_data_dictionary(filename)]
        filename = dir_path+"example_dump2.txt"
        names.append(filename)
        data.append(dump_parser.build_data_dictionary(filename))
        filename = dir_path+"example_dump3.txt"
        names.append(filename)
        data.append(dump_parser.build_data_dictionary(filename))

        series_data = []
        series_data_names = []
        density_series_data = {}
        tracer_x, tracer_y = extract_series_point(data,'time',"density",['x','y','z'], [1.0,2.0,5.0])
        # add data to series dictionary
        density_series_data.update(tracer_x)
        density_series_data.update(tracer_y)
        series_data.append(density_series_data)
        series_data_names.append("original_density")

        # fake a second series that has two times the density
        density_2x_series_data = {}
        density_2x_series_data.update(tracer_x)
        tracer_y["density"]=tracer_y["density"]*2.0
        density_2x_series_data.update(tracer_y)

        series_data.append(density_2x_series_data)
        series_data_names.append("2x_density")

        dump_1d_ploter = plot_1d_dump_dictionary()

        plot_string = '-x time -y density'
        args = dump_1d_ploter.parse_input_string(plot_string)

        print("Is data available", dump_1d_ploter.is_data_available(args, series_data))

        # generate a plot given my plotting arguments, dictionary, and data name
        dump_1d_ploter.plot_1d(args, series_data, series_data_names)

    def test_line_series_plot(self):
        '''
        This test the ability to plot series data using the dump_1d_ploter
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        # initialize my test dump parser
        dump_parser = my_test_opppy_dump_parser()
        filename = dir_path+"example_dump.txt"
        names = [filename]
        # extract all data from the example dump file
        data = [dump_parser.build_data_dictionary(filename)]
        filename = dir_path+"example_dump2.txt"
        names.append(filename)
        data.append(dump_parser.build_data_dictionary(filename))
        filename = dir_path+"example_dump3.txt"
        names.append(filename)
        data.append(dump_parser.build_data_dictionary(filename))

        tracer_t, tracer_grid = extract_series_line(data,'time',"temperature",['x'], [1.0],  [5.0], npts=5 )
        series_data = [series_pair(tracer_t, tracer_grid)]
        series_data_names = ['temperature_series']

        line_series_ploter = plot_line_series_dictionary()

        plot_string = '-x distance -y temperature -ly'
        args = line_series_ploter.parse_input_string(plot_string)

        print("Is data available", line_series_ploter.is_data_available(args, series_data))

        # generate a plot given my plotting arguments, dictionary, and data name
        line_series_ploter.plot_1d_series(args, series_data, series_data_names)

    def test_contour_series_plot(self):
        '''
        This test the ability to plot series data using the dump_1d_ploter
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        # initialize my test dump parser
        dump_parser = my_test_opppy_dump_parser()
        filename = dir_path+"example_dump.txt"
        names = [filename]
        # extract all data from the example dump file
        data = [dump_parser.build_data_dictionary(filename)]
        filename = dir_path+"example_dump2.txt"
        names.append(filename)
        data.append(dump_parser.build_data_dictionary(filename))
        filename = dir_path+"example_dump3.txt"
        names.append(filename)
        data.append(dump_parser.build_data_dictionary(filename))

        tracer_t, tracer_grid = extract_series_2d(data,'time',"temperature",['x','y'], npts=5)
        series_data = series_pair(tracer_t, tracer_grid)

        contour_series_ploter = plot_2d_series_dictionary()

        plot_string = '-x x -y y -d temperature -xlab test_x'
        args = contour_series_ploter.parse_input_string(plot_string)

        print("Is data available", contour_series_ploter.is_data_available(args, series_data))

        # generate a plot given my plotting arguments, dictionary, and data name
        contour_series_ploter.plot_2d_series(args, series_data)

        tracer_t, tracer_grid = extract_series_2d_slice(data,'time',"temperature",['z','y','x'],
                5.0, npts=10)
        series_data = series_pair(tracer_t, tracer_grid)

        plot_string = '-x z -y y -d temperature -xlab test_x'
        args = contour_series_ploter.parse_input_string(plot_string)

        print("Is data available", contour_series_ploter.is_data_available(args, series_data))
        # generate a plot given my plotting arguments, dictionary, and data name
        contour_series_ploter.plot_2d_series(args, series_data)

    def test_2d_series_save_data(self):
        '''
        Test that the 2D series ploter can save its data to ASCII files
        '''
        import tempfile

        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        dump_parser = my_test_opppy_dump_parser()
        data = [dump_parser.build_data_dictionary(dir_path+f) for f in
                ["example_2d_dump.txt", "example_2d_dump_2.txt", "example_2d_dump_3.txt"]]
        tracer_t, tracer_grid = extract_series_2d(data,'time',"temperature",['x','y'], npts=4)
        series_data = series_pair(tracer_t, tracer_grid)

        contour_series_ploter = plot_2d_series_dictionary()
        with tempfile.TemporaryDirectory() as tmp_dir:
            base = os.path.join(tmp_dir, 'saved')
            args = contour_series_ploter.parse_input_string('-x x -y y -d temperature -hp -sd '+base)
            contour_series_ploter.plot_2d_series(args, series_data)
            outfile = base+'_temperature.dat'
            self.assertTrue(os.path.isfile(outfile))
            with open(outfile) as f:
                lines = f.readlines()
            # one header and 4x4 values for each of the 3 series entries
            self.assertEqual(len([line for line in lines if line.startswith('#')]), 3)
            self.assertEqual(len([line for line in lines if not line.startswith('#')]), 3*16)

    def test_2d_series_scaling(self):
        '''
        Test that the 2D series ploter applies its scale options once to the
        plotted data and limits, no matter how many series entries there are
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser

        dump_parser = my_test_opppy_dump_parser()
        data = [dump_parser.build_data_dictionary(dir_path+f) for f in
                ["example_2d_dump.txt", "example_2d_dump_2.txt", "example_2d_dump_3.txt"]]
        tracer_t, tracer_grid = extract_series_2d(data,'time',"temperature",['x','y'], npts=4)
        series_data = series_pair(tracer_t, tracer_grid)

        contour_series_ploter = plot_2d_series_dictionary()
        # the example data spans x=[1,5], y=[1,2] and temperature=[3.1,4.3]
        args = contour_series_ploter.parse_input_string('-x x -y y -d temperature -hp -sv 10 -sx 2 -sy 3')
        PyPlot.close('all')
        contour_series_ploter.plot_2d_series(args, series_data)
        image = PyPlot.gci()
        np.testing.assert_allclose(image.get_clim(), (31., 43.))
        np.testing.assert_allclose(image.get_extent(), (2., 10., 3., 6.))
        np.testing.assert_allclose(image.get_array().max(), 43.)
        PyPlot.close('all')

    def test_2d_scaling(self):
        '''
        Test that the 2D dump ploter scales the image, color limits, and extent
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser
        dump_parser = my_test_opppy_dump_parser()
        data = dump_parser.build_data_dictionary(dir_path+"example_2d_dump.txt")

        dump_2d_ploter = plot_2d_dump_dictionary()
        # the example data spans x=[1,5], y=[1,2] and temperature=[3.1,4.1]
        args = dump_2d_ploter.parse_input_string('-x x -y y -d temperature -hp -sv 10 -sx 2 -sy 3')
        PyPlot.close('all')
        dump_2d_ploter.plot_2d(args, data)
        image = PyPlot.gci()
        np.testing.assert_allclose(image.get_clim(), (31., 41.))
        np.testing.assert_allclose(image.get_extent(), (2., 10., 3., 6.))
        np.testing.assert_allclose([image.get_array().min(), image.get_array().max()], (31., 41.))
        PyPlot.close('all')

    def test_3d_slice_scaling(self):
        '''
        Test that the 3D slice ploter scales the image, color limits, extent and slice location
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser
        dump_parser = my_test_opppy_dump_parser()
        data = dump_parser.build_data_dictionary(dir_path+"example_dump.txt")

        dump_3d_ploter = plot_3d_dump_dictionary()
        # a scaled slice location of 3.0 is z=2 in the dump, which has temperatures [10.1, 14.1]
        args = dump_3d_ploter.parse_input_string('-x x -y y -z z -zs 3.0 -d temperature -hp -sv 10 -sx 2 -sy 3 -sz 1.5')
        PyPlot.close('all')
        dump_3d_ploter.plot_3d_slice(args, data)
        image = PyPlot.gci()
        np.testing.assert_allclose(image.get_extent(), (2., 10., 3., 6.))
        np.testing.assert_allclose([image.get_array().min(), image.get_array().max()], (101., 141.))
        PyPlot.close('all')

    def test_1d_save_data_scaling(self):
        '''
        Test that the 1D ploter scales saved data only once
        '''
        import tempfile
        data = {'x': np.array([1., 2., 3.]), 'y': np.array([4., 5., 6.])}
        dump_1d_ploter = plot_1d_dump_dictionary()
        with tempfile.TemporaryDirectory() as tmp_dir:
            base = os.path.join(tmp_dir, 'saved')
            args = dump_1d_ploter.parse_input_string('-x x -y y -hp -sx 2 -sy 10 -sd '+base)
            dump_1d_ploter.plot_1d(args, [data], ['case'])
            saved = np.loadtxt(base+'_case.y.dat')
        np.testing.assert_allclose(saved, [[2., 40.], [4., 50.], [6., 60.]])
        PyPlot.close('all')

    def test_line_series_scaling(self):
        '''
        Test that the line series ploter scales its axes limits once for all entries
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser
        dump_parser = my_test_opppy_dump_parser()
        data = [dump_parser.build_data_dictionary(dir_path+f) for f in
                ["example_1d_dump.txt", "example_1d_dump_2.txt", "example_1d_dump_3.txt"]]
        tracer_t, tracer_grid = extract_series_line(data,'time',"temperature",['x'], [1.0],  [5.0], npts=5)
        series_data = [series_pair(tracer_t, tracer_grid)]
        temperatures = np.concatenate([np.ravel(g['temperature']) for g in tracer_grid])

        line_series_ploter = plot_line_series_dictionary()
        args = line_series_ploter.parse_input_string('-x distance -y temperature -hp -sx 2 -sy 10')
        PyPlot.close('all')
        line_series_ploter.plot_1d_series(args, series_data, ['temperature_series'])
        axes = PyPlot.gca()
        # the distance along the 1 to 5 line is 0 to 4
        np.testing.assert_allclose(axes.get_xlim(), (0., 8.))
        np.testing.assert_allclose(axes.get_ylim(), (10*temperatures.min(), 10*temperatures.max()))
        PyPlot.close('all')

    def test_1d_plot_max_and_find_max(self):
        '''
        Test that the 1D ploter plots the max marker and finds the max/min y values
        '''
        data = {'x': np.array([0., 1., 2., 3.]), 'y': np.array([1., 5., 2., 0.5])}
        dump_1d_ploter = plot_1d_dump_dictionary()
        args = dump_1d_ploter.parse_input_string('-x x -y y -hp -pm -fmaxy -fminy')
        PyPlot.close('all')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            dump_1d_ploter.plot_1d(args, [data], ['case'])
        lines = PyPlot.gca().lines
        self.assertEqual(len(lines), 2)
        np.testing.assert_allclose(lines[0].get_ydata(), [1., 5., 2., 0.5])
        np.testing.assert_allclose([lines[1].get_xdata(), lines[1].get_ydata()], [[1.], [5.]])
        self.assertIn("max y value  1.0 5.0", output.getvalue())
        self.assertIn("min y value  3.0 0.5", output.getvalue())
        PyPlot.close('all')

    def test_2d_find_max_value(self):
        '''
        Test that the 2D ploter reports the location of the max and min values
        '''
        data = {'x': np.array([1., 2., 1., 2.]), 'y': np.array([1., 1., 2., 2.]),
                'temperature': np.array([1., 5., 2., 3.])}
        dump_2d_ploter = plot_2d_dump_dictionary()
        args = dump_2d_ploter.parse_input_string('-x x -y y -d temperature -hp -fmax -fminv')
        PyPlot.close('all')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            dump_2d_ploter.plot_2d(args, data)
        self.assertIn("temperature max value  2.0 1.0 5.0", output.getvalue())
        self.assertIn("temperature min value  1.0 1.0 1.0", output.getvalue())
        PyPlot.close('all')

    def test_3d_find_max_value(self):
        '''
        Test that the 3D slice ploter reports the location of the max and min values
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser
        data = my_test_opppy_dump_parser().build_data_dictionary(dir_path+"example_dump.txt")
        dump_3d_ploter = plot_3d_dump_dictionary()
        args = dump_3d_ploter.parse_input_string('-x x -y y -z z -zs 2.0 -d temperature -hp -fmax -fminv')
        PyPlot.close('all')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            dump_3d_ploter.plot_3d_slice(args, data)
        # the first max (14.1) and min (3.1) in the example dump
        self.assertIn("temperature max value  1.0 2.0 2.0 14.1", output.getvalue())
        self.assertIn("temperature min value  1.0 1.0 1.0 3.1", output.getvalue())
        PyPlot.close('all')

    def test_option_count_errors(self):
        '''
        Test that mismatched line names, types and colors report their counts and exit
        '''
        from my_test_opppy_dump_parser import my_test_opppy_dump_parser
        data = {'x': np.array([0., 1.]), 'y': np.array([1., 2.])}
        dump_1d_ploter = plot_1d_dump_dictionary()
        for option, message in (("-ln n1 -ln n2", "number of line names =  2"),
                                ("-lt solid -lt dashed", "number of line types =  2"),
                                ("-lc red -lc blue", "number of line colors =  2")):
            args = dump_1d_ploter.parse_input_string('-x x -y y -hp '+option)
            PyPlot.close('all')
            output = io.StringIO()
            with contextlib.redirect_stdout(output), self.assertRaises(SystemExit):
                dump_1d_ploter.plot_1d(args, [data], ['case'])
            self.assertIn(message, output.getvalue())

        dump_parser = my_test_opppy_dump_parser()
        dumps = [dump_parser.build_data_dictionary(dir_path+f) for f in
                 ["example_1d_dump.txt", "example_1d_dump_2.txt", "example_1d_dump_3.txt"]]
        tracer_t, tracer_grid = extract_series_line(dumps,'time',"temperature",['x'], [1.0],  [5.0], npts=5)
        series_data = [series_pair(tracer_t, tracer_grid)]
        line_series_ploter = plot_line_series_dictionary()
        # the series ploter takes one line name, type and color for each series
        for option, message in (("-ln n1 -ln n2", "number of line names =  2"),
                                ("-lt solid -lt dashed", "number of line types =  2"),
                                ("-lc red -lc blue", "number of line colors =  2")):
            args = line_series_ploter.parse_input_string('-x distance -y temperature -hp '+option)
            PyPlot.close('all')
            output = io.StringIO()
            with contextlib.redirect_stdout(output), self.assertRaises(SystemExit):
                line_series_ploter.plot_1d_series(args, series_data, ['temperature_series'])
            self.assertIn(message, output.getvalue())
        # and a matching number of names, types and colors is accepted
        args = line_series_ploter.parse_input_string('-x distance -y temperature -hp -ln mine -lt dashed -lc red')
        PyPlot.close('all')
        line_series_ploter.plot_1d_series(args, series_data, ['temperature_series'])
        self.assertEqual(PyPlot.gca().lines[-1].get_label(), 'temperature_series - mine')
        PyPlot.close('all')

    def test_1d_time_label(self):
        '''
        Test that the 1D ploter labels the line with the time of the dump
        '''
        dump_1d_ploter = plot_1d_dump_dictionary()
        args = dump_1d_ploter.parse_input_string('-x x -y y -hp')
        for time in (2.0, np.array([2.0]), np.array([2.0, 3.0])):
            data = {'x': np.array([0., 1.]), 'y': np.array([1., 2.]), 'time': time}
            PyPlot.close('all')
            dump_1d_ploter.plot_1d(args, [data], ['case'])
            label = PyPlot.gca().lines[0].get_label()
            if np.size(time) == 1:
                self.assertEqual(label, 'case y t=2.00000e+00')
            else:
                self.assertEqual(label, 'case y')
        PyPlot.close('all')

